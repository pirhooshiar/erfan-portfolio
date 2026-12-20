--[[
	Props (client)
	--------------
	Scene-only set pieces and effects, built from plain parts on this client
	and destroyed with the scene. No writing on any prop (the foam finger's
	"#1" matches Kai's real NPC), no brands.

	  bingoTent, fairSign, balloonArch, cottonCandyStand, benchRow, skyPanel,
	  truck, ferrisCart, foamFinger, bingoCard, fluff
	  effects: sparkle, booPuff, pinkPuff, goldSpark, ripple
]]

local Debris = game:GetService("Debris")
local TweenService = game:GetService("TweenService")

local Props = {}

local SPARKLE_TEXTURE = "rbxasset://textures/particles/sparkles_main.dds"
local SMOKE_TEXTURE = "rbxasset://textures/particles/smoke_main.dds"

local WHITE = Color3.fromRGB(248, 248, 248)
local PINK = Color3.fromRGB(255, 150, 200)
local PINK_LIGHT = Color3.fromRGB(255, 196, 224)
local BLUE = Color3.fromRGB(70, 130, 230)
local STEEL = Color3.fromRGB(70, 74, 90)
local WOOD = Color3.fromRGB(214, 168, 108)
local GOLD = Color3.fromRGB(255, 200, 60)

type PartOptions = {
	shape: Enum.PartType?,
	material: Enum.Material?,
	transparency: number?,
	shadow: boolean?,
	className: string?,
}

function Props.part(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3, o: PartOptions?): BasePart
	local opts = o or {}
	local p = Instance.new(opts.className or "Part") :: BasePart
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = opts.material or Enum.Material.SmoothPlastic
	p.Transparency = opts.transparency or 0
	if opts.shape and p:IsA("Part") then
		(p :: Part).Shape = opts.shape
	end
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	p.Anchored = true
	p.CanCollide = false
	p.CanQuery = false
	p.CanTouch = false
	p.CastShadow = if opts.shadow == nil then true else opts.shadow
	p.Parent = parent
	return p
end

local function ball(parent: Instance, name: string, d: number, cf: CFrame, color: Color3, o: PartOptions?): BasePart
	local opts: PartOptions = o or {}
	opts.shape = Enum.PartType.Ball
	return Props.part(parent, name, Vector3.one * d, cf, color, opts)
end

local function cylinder(parent: Instance, name: string, d: number, h: number, cf: CFrame, color: Color3): BasePart
	-- Cylinders run along their X axis; turn them upright.
	return Props.part(parent, name, Vector3.new(h, d, d), cf * CFrame.Angles(0, 0, math.rad(90)), color, {
		shape = Enum.PartType.Cylinder,
	})
end

local function model(parent: Instance, name: string, pivot: CFrame): Model
	local m = Instance.new("Model")
	m.Name = name
	m.WorldPivot = pivot
	m.Parent = parent
	return m
end

---------------------------------------------------------------------------
-- Set pieces
---------------------------------------------------------------------------

-- Striped tent with an open roof (Grandpa floats out through it). Front = -Z of cf.
function Props.bingoTent(parent: Instance, cf: CFrame): Model
	local m = model(parent, "BingoTent", cf)
	local w, d, h = 14, 10, 6
	local stripes = 7
	-- Back and side walls (striped), front left open.
	for i = 0, stripes - 1 do
		local x = -w / 2 + (i + 0.5) * (w / stripes)
		Props.part(
			m,
			"WallBack",
			Vector3.new(w / stripes, h, 0.2),
			cf * CFrame.new(x, h / 2, d / 2),
			if i % 2 == 0 then BLUE else WHITE,
			{ material = Enum.Material.Fabric }
		)
	end
	for _, side in { -1, 1 } do
		for i = 0, 4 do
			local z = -d / 2 + (i + 0.5) * (d / 5)
			Props.part(
				m,
				"WallSide",
				Vector3.new(0.2, h, d / 5),
				cf * CFrame.new(side * w / 2, h / 2, z),
				if i % 2 == 0 then BLUE else WHITE,
				{ material = Enum.Material.Fabric }
			)
		end
	end
	-- Corner poles and a sloped awning ring round the open roof.
	for _, x in { -w / 2, w / 2 } do
		for _, z in { -d / 2, d / 2 } do
			cylinder(m, "Pole", 0.35, h + 1.6, cf * CFrame.new(x, (h + 1.6) / 2, z), WHITE)
		end
	end
	local tilt = math.rad(22)
	for i, spec in
		{
			{ Vector3.new(w + 1, 0.2, 2.4), CFrame.new(0, h + 0.4, -d / 2 + 0.9) * CFrame.Angles(-tilt, 0, 0) },
			{ Vector3.new(w + 1, 0.2, 2.4), CFrame.new(0, h + 0.4, d / 2 - 0.9) * CFrame.Angles(tilt, 0, 0) },
			{ Vector3.new(2.4, 0.2, d), CFrame.new(-w / 2 + 0.9, h + 0.4, 0) * CFrame.Angles(0, 0, tilt) },
			{ Vector3.new(2.4, 0.2, d), CFrame.new(w / 2 - 0.9, h + 0.4, 0) * CFrame.Angles(0, 0, -tilt) },
		}
	do
		Props.part(m, "Awning", spec[1], cf * spec[2], if i % 2 == 0 then BLUE else WHITE, {
			material = Enum.Material.Fabric,
		})
	end
	-- Two tables with plain dotted cards.
	for _, x in { -3.2, 3.2 } do
		Props.part(m, "Table", Vector3.new(4.5, 0.3, 2), cf * CFrame.new(x, 2.4, 1.5), WOOD)
		for _, lx in { -1.4, 1.4 } do
			Props.part(m, "TableLeg", Vector3.new(0.3, 2.3, 0.3), cf * CFrame.new(x + lx, 1.15, 1.5), WOOD)
		end
		for k = -1, 1 do
			Props.part(m, "Card", Vector3.new(1, 0.05, 0.8), cf * CFrame.new(x + k * 1.3, 2.58, 1.5), WHITE)
		end
	end
	return m
end

-- A blank board on two posts. `tipped` lays it over at an angle.
function Props.fairSign(parent: Instance, cf: CFrame, tipped: boolean?): Model
	local m = model(parent, "FairSign", cf)
	local frame = if tipped then cf * CFrame.new(0, 0.6, 0) * CFrame.Angles(math.rad(-74), 0, 0) else cf
	Props.part(m, "Board", Vector3.new(5, 2.6, 0.3), frame * CFrame.new(0, 3.6, 0), WHITE)
	Props.part(m, "Border", Vector3.new(5.3, 2.9, 0.2), frame * CFrame.new(0, 3.6, 0.1), BLUE)
	for _, x in { -2, 2 } do
		Props.part(m, "Post", Vector3.new(0.35, 3.6, 0.35), frame * CFrame.new(x, 1.8, 0.2), WOOD)
	end
	return m
end

-- Plain balloon arch over a path (no lettering). The arch spans cf's X axis.
function Props.balloonArch(parent: Instance, cf: CFrame, width: number?): Model
	local m = model(parent, "BalloonArch", cf)
	local r = (width or 12) / 2
	local colors = {
		Color3.fromRGB(110, 190, 255),
		WHITE,
		PINK,
		Color3.fromRGB(255, 226, 120),
		Color3.fromRGB(160, 220, 120),
	}
	local n = 24
	for i = 0, n do
		local a = math.pi * i / n
		local pos = CFrame.new(math.cos(a) * r, math.sin(a) * r * 1.05 + 0.6, 0)
		ball(m, "Balloon", 1.6, cf * pos, colors[i % #colors + 1], { shadow = false })
		ball(m, "Balloon", 1.3, cf * pos * CFrame.new(0, 0.2, 0.9), colors[(i + 2) % #colors + 1], { shadow = false })
	end
	for _, x in { -r, r } do
		Props.part(m, "Weight", Vector3.new(1.4, 0.8, 1.4), cf * CFrame.new(x, 0.4, 0), STEEL)
	end
	return m
end

-- Pink-and-white cotton candy stand. Front (counter) faces -Z of cf.
function Props.cottonCandyStand(parent: Instance, cf: CFrame): Model
	local m = model(parent, "CottonCandyStand", cf)
	Props.part(m, "Counter", Vector3.new(6, 3, 3), cf * CFrame.new(0, 1.5, 0), WHITE)
	for i = 0, 2 do
		Props.part(m, "CounterStripe", Vector3.new(1, 3.02, 3.02), cf * CFrame.new(-2 + i * 2, 1.5, 0), PINK)
	end
	Props.part(m, "Top", Vector3.new(6.4, 0.3, 3.4), cf * CFrame.new(0, 3.15, 0), PINK_LIGHT)
	cylinder(m, "Machine", 2.2, 0.9, cf * CFrame.new(-1.3, 3.75, 0), STEEL)
	for k = 0, 4 do
		ball(
			m,
			"Candy",
			1.1 + (k % 2) * 0.3,
			cf * CFrame.new(-1.3 + math.cos(k * 1.3) * 0.5, 4.4 + k * 0.15, math.sin(k * 1.3) * 0.5),
			PINK,
			{ shadow = false }
		)
	end
	for k = 0, 2 do
		local x = 1 + k * 0.8
		cylinder(m, "Stick", 0.12, 1, cf * CFrame.new(x, 3.8, -0.4), WHITE)
		ball(m, "Cone", 0.9, cf * CFrame.new(x, 4.5, -0.4), if k == 1 then PINK_LIGHT else PINK, { shadow = false })
	end
	for _, x in { -2.9, 2.9 } do
		for _, z in { -1.4, 1.4 } do
			cylinder(m, "Pole", 0.25, 4, cf * CFrame.new(x, 5.2, z), WHITE)
		end
	end
	for i = 0, 5 do
		Props.part(
			m,
			"Canopy",
			Vector3.new(1.1, 0.25, 4),
			cf * CFrame.new(-2.75 + i * 1.1, 7.3, 0) * CFrame.Angles(math.rad(-8), 0, 0),
			if i % 2 == 0 then PINK else WHITE,
			{ material = Enum.Material.Fabric }
		)
	end
	return m
end

-- A row of plain benches (movie night). Seats face -Z of cf.
function Props.benchRow(parent: Instance, cf: CFrame, length: number): Model
	local m = model(parent, "BenchRow", cf)
	Props.part(m, "Seat", Vector3.new(length, 0.4, 1.4), cf * CFrame.new(0, 1.6, 0), WOOD)
	Props.part(m, "Back", Vector3.new(length, 1.4, 0.3), cf * CFrame.new(0, 2.5, 0.65), WOOD)
	for x = -length / 2 + 0.6, length / 2 - 0.6, 3 do
		Props.part(m, "Leg", Vector3.new(0.3, 1.4, 1.2), cf * CFrame.new(x, 0.7, 0), STEEL)
	end
	return m
end

-- Covers the giant screen with a plain bright sky (no words) for movie night.
function Props.skyPanel(parent: Instance, screenPos: Vector3, size: Vector2): BasePart
	local cf = CFrame.lookAt(screenPos, screenPos + Vector3.new(0, 0, 1)) * CFrame.new(0, 0, -1.1)
	local p = Props.part(parent, "SkyPanel", Vector3.new(size.X, size.Y, 0.1), cf, WHITE, { shadow = false })
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.LightInfluence = 0
	gui.Brightness = 1.8
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 12
	gui.Parent = p
	local bg = Instance.new("Frame")
	bg.Size = UDim2.fromScale(1, 1)
	bg.BorderSizePixel = 0
	bg.BackgroundColor3 = WHITE
	bg.Parent = gui
	local gradient = Instance.new("UIGradient")
	gradient.Rotation = 90
	gradient.Color = ColorSequence.new(Color3.fromRGB(96, 176, 255), Color3.fromRGB(214, 238, 255))
	gradient.Parent = bg
	for _, c in { { 0.22, 0.3, 0.26 }, { 0.62, 0.22, 0.3 }, { 0.8, 0.55, 0.2 }, { 0.35, 0.62, 0.22 } } do
		local cloud = Instance.new("Frame")
		cloud.AnchorPoint = Vector2.new(0.5, 0.5)
		cloud.Position = UDim2.fromScale(c[1], c[2])
		cloud.Size = UDim2.fromScale(c[3], c[3] * 0.35)
		cloud.BackgroundColor3 = WHITE
		cloud.BorderSizePixel = 0
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0.5, 0)
		corner.Parent = cloud
		cloud.Parent = bg
	end
	return p
end

-- Delivery truck without any logo. Drives toward -Z of cf (its front).
function Props.truck(parent: Instance, cf: CFrame): Model
	local m = model(parent, "Truck", cf)
	Props.part(m, "Cargo", Vector3.new(5, 5, 9), cf * CFrame.new(0, 3.6, 2.5), WHITE)
	Props.part(m, "Cab", Vector3.new(5, 3.8, 3.4), cf * CFrame.new(0, 3, -3.6), Color3.fromRGB(110, 170, 235))
	Props.part(
		m,
		"Windshield",
		Vector3.new(4.4, 1.6, 0.2),
		cf * CFrame.new(0, 4, -5.32),
		Color3.fromRGB(170, 210, 240),
		{ material = Enum.Material.Glass, transparency = 0.3 }
	)
	Props.part(m, "Bumper", Vector3.new(5.2, 0.6, 0.5), cf * CFrame.new(0, 1.5, -5.5), STEEL)
	for _, x in { -2.4, 2.4 } do
		for _, z in { -3.4, 4.2 } do
			Props.part(
				m,
				"Wheel",
				Vector3.new(0.6, 2, 2),
				cf * CFrame.new(x, 1, z),
				Color3.fromRGB(30, 30, 34),
				{ shape = Enum.PartType.Cylinder }
			)
		end
	end
	for _, x in { -1.8, 1.8 } do
		Props.part(
			m,
			"Lamp",
			Vector3.new(0.8, 0.5, 0.1),
			cf * CFrame.new(x, 2.3, -5.35),
			Color3.fromRGB(255, 244, 200),
			{
				material = Enum.Material.Neon,
			}
		)
	end
	return m
end

export type FerrisCart = {
	model: Model,
	hang: CFrame, -- hinge point at the top of the rod
	bar: BasePart, -- grab bar on the cart's -X top edge
	hinge: BasePart,
	crack: BasePart,
	angle: number,
	setAngle: (FerrisCart, number) -> (),
}

-- A scene copy of the top Ferris cart (bigger, open gondola with a grab bar).
-- It hangs from `hang` and tips about the wheel's Z axis.
function Props.ferrisCart(parent: Instance, hang: CFrame): FerrisCart
	local m = model(parent, "SceneCart", hang)
	local color = Color3.fromRGB(45, 110, 220)
	local hinge = Props.part(m, "Hinge", Vector3.new(0.7, 0.7, 0.9), hang, STEEL, { material = Enum.Material.Metal })
	local crack = Props.part(
		m,
		"CrackedHinge",
		Vector3.new(0.12, 0.6, 0.95),
		hang * CFrame.new(0.15, -0.05, 0) * CFrame.Angles(0, 0, math.rad(25)),
		Color3.fromRGB(20, 20, 24),
		{ transparency = 1 }
	)
	Props.part(m, "Rod", Vector3.new(0.3, 1.2, 0.3), hang * CFrame.new(0, -0.6, 0), STEEL)
	Props.part(m, "Roof", Vector3.new(4.4, 0.4, 3.6), hang * CFrame.new(0, -1.4, 0), color)
	for _, x in { -1.95, 1.95 } do
		for _, z in { -1.5, 1.5 } do
			Props.part(m, "Post", Vector3.new(0.2, 3.4, 0.2), hang * CFrame.new(x, -3.2, z), WHITE)
		end
	end
	Props.part(m, "Floor", Vector3.new(4, 0.3, 3.2), hang * CFrame.new(0, -6.85, 0), color)
	Props.part(m, "SideNorth", Vector3.new(4, 2, 0.25), hang * CFrame.new(0, -6, -1.6), color)
	Props.part(m, "SideSouth", Vector3.new(4, 2, 0.25), hang * CFrame.new(0, -6, 1.6), color)
	Props.part(m, "SideWest", Vector3.new(0.25, 2, 3.2), hang * CFrame.new(-1.9, -6, 0), color)
	Props.part(m, "SideEast", Vector3.new(0.25, 2, 3.2), hang * CFrame.new(1.9, -6, 0), color)
	Props.part(m, "Trim", Vector3.new(4.2, 0.2, 3.4), hang * CFrame.new(0, -5, 0), WHITE, { transparency = 0 })
	local bar = Props.part(
		m,
		"Bar",
		Vector3.new(3.6, 0.22, 0.22),
		hang * CFrame.new(-2.05, -5, 0) * CFrame.Angles(0, math.rad(90), 0),
		Color3.fromRGB(210, 214, 222),
		{ shape = Enum.PartType.Cylinder, material = Enum.Material.Metal }
	)
	local cart: FerrisCart = {
		model = m,
		hang = hang,
		bar = bar,
		hinge = hinge,
		crack = crack,
		angle = 0,
		setAngle = function(self: FerrisCart, degrees: number)
			self.angle = degrees
			self.model:PivotTo(self.hang * CFrame.Angles(0, 0, math.rad(degrees)))
		end,
	}
	return cart
end

-- A loose copy of Kai's foam "#1" finger. Pivot = palm centre; finger up = +Y.
function Props.foamFinger(parent: Instance, cf: CFrame): Model
	local m = model(parent, "FoamFingerProp", cf)
	local red = Color3.fromRGB(232, 40, 52)
	local s = 0.85
	local palm = Props.part(m, "Palm", Vector3.new(1.4, 1.2, 1.4) * s, cf, red)
	Props.part(m, "Finger", Vector3.new(0.5, 1.8, 0.5) * s, cf * CFrame.new(0, 1.45 * s, 0.05 * s), red)
	Props.part(
		m,
		"Thumb",
		Vector3.new(0.4, 0.7, 0.4) * s,
		cf * CFrame.new(0.6 * s, 0.15 * s, -0.35 * s) * CFrame.Angles(0, 0, math.rad(25)),
		red
	)
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.LightInfluence = 0
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 100
	gui.Parent = palm
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = WHITE
	label.Text = "#1"
	label.Parent = gui
	m.PrimaryPart = palm
	return m
end

-- Grandpa's plain bingo card (white, dots, no numbers).
function Props.bingoCard(parent: Instance, cf: CFrame): Model
	local m = model(parent, "BingoCard", cf)
	local card = Props.part(m, "Card", Vector3.new(1.8, 1.4, 0.08), cf, WHITE)
	m.PrimaryPart = card
	for r = 0, 2 do
		for c = 0, 3 do
			if (r + c) % 2 == 0 then
				Props.part(
					m,
					"Dot",
					Vector3.new(0.22, 0.22, 0.02),
					cf * CFrame.new(-0.6 + c * 0.4, 0.4 - r * 0.4, -0.05),
					if (r * 4 + c) % 3 == 0 then Color3.fromRGB(230, 70, 90) else BLUE,
					{ shadow = false }
				)
			end
		end
	end
	return m
end

-- Welds an anchored prop model to a body part so it follows the animation.
function Props.weld(m: Model, bodyPart: BasePart)
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false
			d.Massless = true
			local w = Instance.new("WeldConstraint")
			w.Part0 = bodyPart
			w.Part1 = d
			w.Parent = d
		end
	end
end

-- Pink cotton candy fluff stuck on an actor (head and shoulders).
function Props.fluff(parent: Instance, head: BasePart, torso: BasePart)
	local m = Instance.new("Model")
	m.Name = "Fluff"
	m.Parent = parent
	local spots = {
		{ head, CFrame.new(0.4, 0.55, -0.1), 0.8 },
		{ head, CFrame.new(-0.5, 0.45, 0.2), 0.7 },
		{ torso, CFrame.new(0.9, 0.95, 0), 0.9 },
		{ torso, CFrame.new(-0.8, 0.9, -0.2), 0.75 },
		{ torso, CFrame.new(0.2, -0.3, -0.55), 0.6 },
	}
	for i, s in spots do
		local bodyPart = s[1] :: BasePart
		local sz = (s[3] :: number) * (bodyPart.Size.Y / (if bodyPart == head then 1 else 2))
		local b = ball(m, "Fluff" .. i, sz, bodyPart.CFrame * (s[2] :: CFrame), PINK_LIGHT, { shadow = false })
		b.Anchored = false
		b.Massless = true
		local w = Instance.new("WeldConstraint")
		w.Part0 = bodyPart
		w.Part1 = b
		w.Parent = b
	end
	return m
end

---------------------------------------------------------------------------
-- Effects
---------------------------------------------------------------------------

local function emitter(holder: BasePart, props: { [string]: any }): ParticleEmitter
	local e = Instance.new("ParticleEmitter")
	for k, v in props do
		(e :: any)[k] = v
	end
	e.Parent = holder
	return e
end

local function holder(parent: Instance, pos: Vector3, size: Vector3?): BasePart
	return Props.part(parent, "FxHolder", size or Vector3.one, CFrame.new(pos), WHITE, {
		transparency = 1,
		shadow = false,
	})
end

-- Gold sparkles around a body part for `seconds` (cheered = glowing).
function Props.sparkle(parent: Instance, part: BasePart, seconds: number, rate: number?)
	local e = Instance.new("ParticleEmitter")
	e.Name = "FilmSparkle"
	e.Texture = SPARKLE_TEXTURE
	e.Color = ColorSequence.new(GOLD, Color3.fromRGB(255, 250, 220))
	e.LightEmission = 1
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.3),
		NumberSequenceKeypoint.new(0.5, 0.6),
		NumberSequenceKeypoint.new(1, 0),
	})
	e.Lifetime = NumberRange.new(0.6, 1.2)
	e.Rate = rate or 30
	e.Speed = NumberRange.new(1, 3)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Parent = part
	local light = Instance.new("PointLight")
	light.Name = "FilmGlow"
	light.Color = GOLD
	light.Range = 10
	light.Brightness = 1.4
	light.Parent = part
	task.delay(seconds, function()
		if e.Parent then
			e.Enabled = false
			TweenService:Create(light, TweenInfo.new(0.5), { Brightness = 0 }):Play()
		end
	end)
	return e
end

-- A gray "boo" cloud rising from a point (plain cloud, no text).
function Props.booPuff(parent: Instance, pos: Vector3, drift: Vector3?)
	local grey = Color3.fromRGB(128, 128, 136)
	local m = Instance.new("Model")
	m.Name = "BooPuff"
	m.Parent = parent
	local goal = pos + (drift or Vector3.new(0, 4, 0))
	for k = 0, 2 do
		local offset = Vector3.new((k - 1) * 0.45, (k % 2) * 0.2, 0)
		local b = ball(m, "Puff", 0.6, CFrame.new(pos + offset), grey, { shadow = false, transparency = 0.1 })
		local info = TweenInfo.new(1.6, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
		TweenService:Create(b, info, {
			Position = goal + offset * 1.6,
			Size = Vector3.one * 1.5,
			Transparency = 1,
		}):Play()
	end
	Debris:AddItem(m, 1.8)
end

-- The big pink puff when Gloom and Kai land in the stand.
function Props.pinkPuff(parent: Instance, pos: Vector3)
	local h = holder(parent, pos, Vector3.new(3, 1, 3))
	local e = emitter(h, {
		Texture = SMOKE_TEXTURE,
		Color = ColorSequence.new(PINK, PINK_LIGHT),
		Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 2),
			NumberSequenceKeypoint.new(1, 6),
		}),
		Transparency = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.1),
			NumberSequenceKeypoint.new(1, 1),
		}),
		Lifetime = NumberRange.new(1.2, 2),
		Speed = NumberRange.new(6, 14),
		SpreadAngle = Vector2.new(180, 180),
		Drag = 3,
		Rate = 0,
	})
	e:Emit(60)
	local m = Instance.new("Model")
	m.Name = "PinkPuff"
	m.Parent = parent
	for k = 0, 9 do
		local a = k / 10 * math.pi * 2
		local b = ball(m, "Puff", 1.5, CFrame.new(pos), PINK_LIGHT, { shadow = false })
		TweenService:Create(b, TweenInfo.new(1.4, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
			Position = pos + Vector3.new(math.cos(a) * 5, 1.5 + (k % 3), math.sin(a) * 5),
			Size = Vector3.one * 4,
			Transparency = 1,
		}):Play()
	end
	Debris:AddItem(m, 1.6)
	Debris:AddItem(h, 2.5)
end

-- One gold spark that flares in a chest (the "one cheer" payoff).
function Props.goldSpark(parent: Instance, torso: BasePart)
	local spark = ball(parent, "GoldSpark", 0.15, torso.CFrame * CFrame.new(0.3, 0.1, -0.6), GOLD, {
		material = Enum.Material.Neon,
		shadow = false,
	})
	spark.Anchored = false
	spark.Massless = true
	local w = Instance.new("WeldConstraint")
	w.Part0 = torso
	w.Part1 = spark
	w.Parent = spark
	local light = Instance.new("PointLight")
	light.Color = GOLD
	light.Range = 0
	light.Brightness = 3
	light.Parent = spark
	TweenService:Create(spark, TweenInfo.new(0.35, Enum.EasingStyle.Back, Enum.EasingDirection.Out), {
		Size = Vector3.one * 0.7,
	}):Play()
	TweenService:Create(light, TweenInfo.new(0.35), { Range = 12 }):Play()
	local e = Instance.new("ParticleEmitter")
	e.Texture = SPARKLE_TEXTURE
	e.Color = ColorSequence.new(GOLD)
	e.LightEmission = 1
	e.Size = NumberSequence.new(0.4, 0)
	e.Lifetime = NumberRange.new(0.4, 0.8)
	e.Speed = NumberRange.new(3, 6)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Rate = 0
	e.Parent = spark
	e:Emit(24)
	return spark
end

-- An expanding ring in the air (Kai's voice).
function Props.ripple(parent: Instance, cf: CFrame)
	local ring = Props.part(
		parent,
		"Ripple",
		Vector3.new(0.1, 1, 1),
		cf * CFrame.Angles(0, math.rad(90), 0),
		WHITE,
		{ shape = Enum.PartType.Cylinder, transparency = 0.4, shadow = false, material = Enum.Material.ForceField }
	)
	TweenService:Create(ring, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		Size = Vector3.new(0.1, 14, 14),
		Transparency = 1,
	}):Play()
	Debris:AddItem(ring, 1)
end

return Props
