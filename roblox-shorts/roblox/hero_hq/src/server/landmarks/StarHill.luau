--[[
	StarHill
	--------
	Builds Starlight Hill from plain parts (all anchored, smooth, no assets):
	  * the walkway from the gym to the hill, with lantern posts and an arch,
	  * a three-tier stepped hill with walkable ramps,
	  * the observatory (dome, star beacon) and the big telescope,
	  * the campfire circle with log seats and string lights,
	  * hangouts: hammocks, bean bags, a picnic blanket,
	  * the lantern stand.
	Positions live in LandmarkSpec. Model names avoid the words "light" and
	"lantern" on purpose (QA treats those as "allowed to float"); only the
	bulbs and lantern heads that really hang use them.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Layout = require(ReplicatedStorage.Shared.Layout)
local Spec = require(script.Parent.LandmarkSpec)

local C = Layout.Colors
local part = CityParts.part
local standing = CityParts.standing
local pillar = CityParts.pillar
local disc = CityParts.disc
local trim = CityParts.trim

local P = {
	HillGreen = Color3.fromRGB(110, 186, 98),
	HillDark = Color3.fromRGB(92, 166, 86),
	Stone = Color3.fromRGB(176, 172, 166),
	Path = Color3.fromRGB(226, 214, 190),
	Violet = Color3.fromRGB(150, 120, 255),
	Night = Color3.fromRGB(46, 52, 98),
	DomeWhite = Color3.fromRGB(236, 238, 248),
	Brass = Color3.fromRGB(214, 170, 82),
	Ember = Color3.fromRGB(255, 150, 60),
	Log = Color3.fromRGB(128, 86, 54),
	Canvas = Color3.fromRGB(255, 120, 90),
	Teal = Color3.fromRGB(80, 200, 190),
	Glass = Color3.fromRGB(170, 220, 255),
	PaperWarm = Color3.fromRGB(255, 186, 96),
}

local BULB_COLORS = {
	Color3.fromRGB(255, 214, 120),
	Color3.fromRGB(255, 150, 190),
	Color3.fromRGB(150, 210, 255),
	Color3.fromRGB(190, 255, 160),
}

local StarHill = {}

-- A light that the night loop (NightShow) turns on at dusk and off at dawn.
local function nightLight(parentPart: BasePart, color: Color3, range: number, brightness: number): PointLight
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = range
	light.Brightness = brightness
	light.Shadows = false
	light.Enabled = false
	light:SetAttribute("LandmarkNight", true)
	light.Parent = parentPart
	return light
end

-- A ramp (WedgePart) rising `rise` studs toward +X from lowX to highX.
-- A wedge's high edge is its local +Z side, so local +Z points along +X.
local function ramp(parent: Instance, lowX: number, highX: number, bottomY: number, z: number, width: number)
	local rise = 3
	local len = highX - lowX
	local center = Vector3.new((lowX + highX) / 2, bottomY + rise / 2, z)
	local dir = Vector3.xAxis
	part(
		parent,
		"HillRamp",
		Vector3.new(width, rise, len),
		CFrame.lookAt(center, center - dir),
		P.Path,
		{ className = "WedgePart" }
	)
end

---------------------------------------------------------------------------
-- Walkway, lamps and arch
---------------------------------------------------------------------------

local function walkway(root: Model)
	local m = CityParts.model(root, "Walkway")
	for i, r in Spec.PATH do
		local w, d = r[2] - r[1], r[4] - r[3]
		standing(m, "WalkSlab", Vector3.new(w, 0.2, d), (r[1] + r[2]) / 2, 0, (r[3] + r[4]) / 2, P.Path, {
			castShadow = false,
		})
		-- A violet centre stripe on the long runs inside the zone.
		if i == 3 then
			standing(
				m,
				"WalkStripe",
				Vector3.new(1, 0.02, d - 2),
				(r[1] + r[2]) / 2,
				0.2,
				(r[3] + r[4]) / 2,
				P.Violet,
				trim()
			)
		elseif i == 4 then
			standing(
				m,
				"WalkStripe",
				Vector3.new(w - 6, 0.02, 1),
				(r[1] + r[2]) / 2 + 3,
				0.2,
				(r[3] + r[4]) / 2,
				P.Violet,
				trim()
			)
		end
	end

	-- Lantern posts along the way: a dark post with a glowing paper head.
	for _, at in Spec.PATH_LAMPS do
		local post = CityParts.model(m, "PathPost")
		pillar(post, "Post", 0.5, 7, at.X, 0, at.Z, C.Trunk, { castShadow = false })
		standing(post, "PostArm", Vector3.new(0.3, 0.3, 0.3), at.X, 7, at.Z, C.Dark, trim())
		local head = standing(post, "LanternHead", Vector3.new(1.2, 1.5, 1.2), at.X, 5.5, at.Z, P.PaperWarm, {
			material = Enum.Material.Neon,
			canCollide = false,
			castShadow = false,
			transparency = 0.1,
		})
		nightLight(head, Color3.fromRGB(255, 190, 120), 16, 1.2)
	end

	-- The entrance arch over the path inside the zone.
	local arch = CityParts.model(m, "EntranceArch")
	local z = Spec.ARCH_Z
	for _, x in { 225.5, 234.5 } do
		standing(arch, "ArchPost", Vector3.new(1, 11, 1), x, 0, z, C.Trunk)
	end
	local board = standing(arch, "ArchBoard", Vector3.new(11, 2.2, 0.6), 230, 11, z, P.Night)
	CityParts.sign(board, Enum.NormalId.Front, "STARLIGHT HILL", Color3.fromRGB(255, 230, 140))
	CityParts.sign(board, Enum.NormalId.Back, "STARLIGHT HILL", Color3.fromRGB(255, 230, 140))
	for _, x in { 225.5, 234.5 } do
		local star = part(
			arch,
			"ArchStarGlow",
			Vector3.new(1.2, 1.2, 0.4),
			CFrame.new(x, 14, z) * CFrame.Angles(0, 0, math.rad(45)),
			Color3.fromRGB(255, 220, 110),
			{ material = Enum.Material.Neon, canCollide = false, castShadow = false }
		)
		star:SetAttribute("QAAllowFloat", true)
	end
end

---------------------------------------------------------------------------
-- Hill, observatory, telescope
---------------------------------------------------------------------------

local function hill(root: Model)
	local m = CityParts.model(root, "Hill")
	for i, t in Spec.TIERS do
		local color = if i % 2 == 1 then P.HillGreen else P.HillDark
		standing(
			m,
			"HillTier",
			Vector3.new(t[2] - t[1], t[6] - t[5], t[4] - t[3]),
			(t[1] + t[2]) / 2,
			t[5],
			(t[3] + t[4]) / 2,
			color
		)
	end
	for _, r in Spec.RAMPS do
		ramp(m, r[1], r[2], r[3], Spec.RAMP_Z, Spec.RAMP_WIDTH)
	end

	-- Rocks and round bushes on the ledges (clear of the ramp lane).
	local decor = {
		{ 280, 3, -133, "bush" },
		{ 330, 3, -132, "bush" },
		{ 281, 3, -168, "rock" },
		{ 330, 3, -167, "bush" },
		{ 293, 6, -139, "rock" },
		{ 318, 6, -161, "bush" },
		{ 318, 6, -139, "bush" },
	}
	for _, d in decor do
		if d[4] == "bush" then
			part(m, "HillBush", Vector3.new(3, 3, 3), CFrame.new(d[1], d[2] + 1.3, d[3]), C.Leaf, {
				shape = Enum.PartType.Ball,
				castShadow = false,
			})
		else
			part(
				m,
				"HillRock",
				Vector3.new(2.6, 1.6, 2),
				CFrame.new(d[1], d[2] + 0.75, d[3]) * CFrame.Angles(0, math.rad(25), 0),
				P.Stone
			)
		end
	end

	-- Two benches on the second tier's town side, looking out over the town (+Z).
	for _, at in { Vector3.new(300, 6, -138.6), Vector3.new(310, 6, -138.6) } do
		local bench = CityParts.model(m, "HillBench")
		standing(bench, "BenchLeg", Vector3.new(0.4, 1.4, 1.4), at.X - 2, at.Y, at.Z, C.Trunk)
		standing(bench, "BenchLeg", Vector3.new(0.4, 1.4, 1.4), at.X + 2, at.Y, at.Z, C.Trunk)
		local seat = standing(bench, "BenchSeat", Vector3.new(5, 0.4, 1.6), at.X, at.Y + 1.4, at.Z, C.Wood, {
			className = "Seat",
			canTouch = true,
		})
		seat.CFrame = seat.CFrame * CFrame.Angles(0, math.pi, 0) -- a Seat faces -Z; turn it to face +Z
		standing(bench, "BenchBack", Vector3.new(5, 1.4, 0.3), at.X, at.Y + 1.8, at.Z - 0.75, C.Wood)
	end
	return m
end

local function observatory(root: Model)
	local m = CityParts.model(root, "Observatory")
	local o = Spec.OBSERVATORY
	pillar(m, "ObservatoryWall", 10, 7, o.X, o.Y, o.Z, P.DomeWhite)
	disc(m, "DomeRing", 10.8, 0.6, o.X, o.Y + 7.3, o.Z, P.Violet, trim())
	part(m, "Dome", Vector3.new(10, 10, 10), CFrame.new(o.X, o.Y + 7, o.Z), P.DomeWhite, {
		shape = Enum.PartType.Ball,
	})
	-- A dark slit up the dome's west face, and the door below it.
	part(
		m,
		"DomeSlit",
		Vector3.new(1.4, 4, 1.6),
		CFrame.new(o.X - 4.4, o.Y + 9.2, o.Z) * CFrame.Angles(0, 0, math.rad(-35)),
		P.Night,
		trim()
	)
	standing(m, "ObservatoryDoor", Vector3.new(0.4, 5, 3), o.X - 5, o.Y, o.Z, P.Night)
	local plate = standing(m, "DoorSign", Vector3.new(0.3, 1, 4.4), o.X - 5.2, o.Y + 5.3, o.Z, P.Violet, trim())
	CityParts.sign(plate, Enum.NormalId.Left, "OBSERVATORY", C.White)

	-- Star beacon on top of the dome: seen from far away at night.
	local beacon = CityParts.model(m, "StarBeacon")
	local top = o.Y + 12
	pillar(beacon, "BeaconPole", 0.6, 6, o.X, top - 0.5, o.Z, P.Brass, { castShadow = false })
	local sy = top + 7
	local starColor = Color3.fromRGB(255, 224, 120)
	for i = 0, 3 do
		local yaw = if i < 2 then 0 else math.rad(90)
		local roll = if i % 2 == 0 then 0 else math.rad(45)
		part(
			beacon,
			"StarPoint",
			Vector3.new(2.6, 2.6, 0.5),
			CFrame.new(o.X, sy, o.Z) * CFrame.Angles(0, yaw, 0) * CFrame.Angles(0, 0, roll),
			starColor,
			{ material = Enum.Material.Neon, canCollide = false, castShadow = false }
		)
	end
	local core = part(beacon, "StarCore", Vector3.new(1.6, 1.6, 1.6), CFrame.new(o.X, sy, o.Z), C.White, {
		shape = Enum.PartType.Ball,
		material = Enum.Material.Neon,
		canCollide = false,
		castShadow = false,
	})
	nightLight(core, Color3.fromRGB(255, 220, 140), 40, 3)
	return m, core
end

local function telescope(root: Model): ProximityPrompt
	local m = CityParts.model(root, "Telescope")
	local t = Spec.TELESCOPE
	disc(m, "ScopeBase", 3.4, 0.4, t.X, t.Y + 0.4, t.Z, P.Night)
	pillar(m, "ScopePedestal", 1.4, 3.2, t.X, t.Y + 0.4, t.Z, P.Night)
	local pivot = Vector3.new(t.X, t.Y + 4.2, t.Z)
	local yoke = part(m, "ScopeMount", Vector3.new(1.6, 1.2, 1.6), CFrame.new(pivot - Vector3.new(0, 0.6, 0)), P.Brass)
	-- The tube points up into the north-east sky.
	local dir = Vector3.new(0.55, 0.6, 0.58).Unit
	local tubeCenter = pivot + dir * 1.6
	local axisCF = CFrame.lookAt(tubeCenter, tubeCenter + dir) * CFrame.Angles(0, math.rad(90), 0)
	part(m, "ScopeTube", Vector3.new(8, 1.8, 1.8), axisCF, P.DomeWhite, { shape = Enum.PartType.Cylinder })
	part(m, "ScopeBand", Vector3.new(0.6, 2.1, 2.1), axisCF, P.Violet, {
		shape = Enum.PartType.Cylinder,
		canCollide = false,
		castShadow = false,
	})
	part(m, "ScopeLensGlow", Vector3.new(0.2, 1.5, 1.5), axisCF * CFrame.new(4.05, 0, 0), P.Glass, {
		shape = Enum.PartType.Cylinder,
		material = Enum.Material.Neon,
		canCollide = false,
		castShadow = false,
	})
	part(m, "ScopeEyepiece", Vector3.new(1.4, 0.7, 0.7), axisCF * CFrame.new(-4.4, 0, 0), C.Dark, {
		shape = Enum.PartType.Cylinder,
		canCollide = false,
		castShadow = false,
	})

	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "StarGaze"
	prompt.ActionText = "Look at the stars"
	prompt.ObjectText = "Telescope"
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt:SetAttribute("Eye", pivot + Vector3.new(0, 1.5, 0))
	prompt:SetAttribute("Look", dir)
	prompt.Parent = yoke
	return prompt
end

---------------------------------------------------------------------------
-- Campfire circle
---------------------------------------------------------------------------

local function campfire(root: Model)
	local m = CityParts.model(root, "Campfire")
	local c = Spec.CAMPFIRE
	disc(m, "CampFloor", 22, 0.2, c.X, 0.2, c.Z, P.Stone, { castShadow = false })

	-- Fire pit: a ring of stones, crossed logs and the flames.
	for i = 0, 7 do
		local a = i * math.pi / 4
		local pos = Vector3.new(c.X + math.cos(a) * 2.4, 0.2 + 0.45, c.Z + math.sin(a) * 2.4)
		part(m, "PitStone", Vector3.new(1.4, 0.9, 1.1), CFrame.lookAt(pos, Vector3.new(c.X, pos.Y, c.Z)), C.Concrete)
	end
	for i = 0, 2 do
		local a = i * math.pi / 3
		part(
			m,
			"PitLog",
			Vector3.new(3.2, 0.6, 0.6),
			CFrame.new(c.X, 0.5, c.Z) * CFrame.Angles(0, a, 0),
			P.Log,
			{ shape = Enum.PartType.Cylinder, canCollide = false }
		)
	end
	-- An invisible guard keeps feet out of the flames (the fire never hurts).
	local guard = pillar(m, "PitGuard", 4.6, 3, c.X, 0.2, c.Z, C.Dark, { castShadow = false })
	guard.Transparency = 1
	local flame = standing(m, "FireGlow", Vector3.new(1, 1, 1), c.X, 0.4, c.Z, P.Ember, {
		canCollide = false,
		castShadow = false,
		transparency = 1,
	})
	pcall(function()
		local fire = Instance.new("Fire")
		fire.Size = 5
		fire.Heat = 9
		fire.Color = Color3.fromRGB(255, 140, 50)
		fire.SecondaryColor = Color3.fromRGB(255, 220, 90)
		fire.Parent = flame
		local smoke = Instance.new("Smoke")
		smoke.Size = 2
		smoke.Opacity = 0.08
		smoke.RiseVelocity = 3
		smoke.Color = Color3.fromRGB(220, 220, 230)
		smoke.Parent = flame
	end)
	local fireLight = Instance.new("PointLight")
	fireLight.Name = "FireLight"
	fireLight.Color = Color3.fromRGB(255, 160, 80)
	fireLight.Range = 22
	fireLight.Brightness = 2
	fireLight.Shadows = false
	fireLight.Parent = flame

	-- Log seats around the fire (the west gap is the way in).
	for i = 0, 5 do
		local a = i * math.pi / 3
		if i ~= 3 then
			local pos = Vector3.new(c.X + math.cos(a) * 7.5, 0.2 + 0.9, c.Z + math.sin(a) * 7.5)
			part(m, "LogSeat", Vector3.new(5, 1.8, 1.8), CFrame.lookAt(pos, Vector3.new(c.X, pos.Y, c.Z)), P.Log, {
				className = "Seat",
				shape = Enum.PartType.Cylinder,
				canTouch = true,
			})
		end
	end

	-- String lights on four poles around the circle.
	local poles = {
		Vector3.new(c.X - 9, 0, c.Z - 9),
		Vector3.new(c.X + 9, 0, c.Z - 9),
		Vector3.new(c.X + 9, 0, c.Z + 9),
		Vector3.new(c.X - 9, 0, c.Z + 9),
	}
	local height = 9
	for _, p in poles do
		pillar(m, "CampPole", 0.5, height, p.X, 0, p.Z, C.Trunk, { castShadow = false })
	end
	local strands = CityParts.model(m, "StringLights")
	local k = 0
	for i = 1, 4 do
		local a = poles[i] + Vector3.new(0, height - 0.4, 0)
		local b = poles[i % 4 + 1] + Vector3.new(0, height - 0.4, 0)
		local mid = (a + b) / 2 - Vector3.new(0, 1.2, 0)
		CityParts.beam(strands, "StringWire", a, mid, 0.08, C.Dark, trim())
		CityParts.beam(strands, "StringWire", mid, b, 0.08, C.Dark, trim())
		for j = 1, 5 do
			local f = j / 6
			-- Follow the two straight halves of the sagging wire.
			local onWire = if f <= 0.5 then a:Lerp(mid, f * 2) else mid:Lerp(b, (f - 0.5) * 2)
			k += 1
			part(
				strands,
				"Bulb",
				Vector3.new(0.5, 0.5, 0.5),
				CFrame.new(onWire - Vector3.new(0, 0.3, 0)),
				BULB_COLORS[k % #BULB_COLORS + 1],
				{ shape = Enum.PartType.Ball, material = Enum.Material.Neon, canCollide = false, castShadow = false }
			)
		end
	end
	return m
end

---------------------------------------------------------------------------
-- Hangouts: hammocks, bean bags, picnic blanket, lantern stand
---------------------------------------------------------------------------

local function hangouts(root: Model)
	local m = CityParts.model(root, "Hangouts")

	for i, at in Spec.HAMMOCKS do
		local h = CityParts.model(m, "Hammock")
		local x0, x1 = at.X - 7, at.X + 7
		pillar(h, "HammockPost", 0.8, 6, x0, 0, at.Z, C.Trunk)
		pillar(h, "HammockPost", 0.8, 6, x1, 0, at.Z, C.Trunk)
		local bedColor = if i == 1 then P.Teal else P.Canvas
		standing(h, "HammockBed", Vector3.new(9, 0.4, 2.8), at.X, 2, at.Z, bedColor, {
			className = "Seat",
			canTouch = true,
			material = Enum.Material.Fabric,
		})
		for _, s in { -1, 1 } do
			local postTop = Vector3.new(at.X + s * 6.6, 4.6, at.Z)
			local bedEnd = Vector3.new(at.X + s * 4.5, 2.4, at.Z)
			CityParts.beam(h, "HammockRope", postTop, bedEnd, 0.25, C.Wood, trim())
		end
	end

	for i, at in Spec.BEANBAGS do
		local b = CityParts.model(m, "BeanBag")
		local color = BULB_COLORS[(i % #BULB_COLORS) + 1]:Lerp(C.Royal, 0.35)
		-- Face +Z, toward the hammocks and the campfire; the back cushion is on the -Z side.
		part(b, "BeanBack", Vector3.new(3, 3, 3), CFrame.new(at.X, 1.4, at.Z - 1.1), color, {
			shape = Enum.PartType.Ball,
			material = Enum.Material.Fabric,
		})
		local seat = standing(b, "BeanSeat", Vector3.new(3, 1.2, 2.6), at.X, 0, at.Z + 0.4, color, {
			className = "Seat",
			canTouch = true,
			material = Enum.Material.Fabric,
		})
		seat.CFrame = seat.CFrame * CFrame.Angles(0, math.pi, 0) -- a Seat faces -Z
	end

	-- Picnic blanket with a basket.
	local pic = CityParts.model(m, "Picnic")
	local p = Spec.PICNIC
	standing(pic, "Blanket", Vector3.new(8, 0.12, 8), p.X, 0, p.Z, C.Red, {
		material = Enum.Material.Fabric,
		castShadow = false,
	})
	for j = -1, 1 do
		standing(pic, "BlanketStripe", Vector3.new(8, 0.02, 1), p.X, 0.12, p.Z + j * 2.6, C.White, trim())
	end
	standing(pic, "Basket", Vector3.new(2, 1.2, 1.4), p.X + 2.2, 0.12, p.Z - 2.2, C.Wood)
	standing(pic, "BasketLid", Vector3.new(2.1, 0.2, 1.5), p.X + 2.2, 1.32, p.Z - 2.2, C.Trunk, trim())
	for _, off in { Vector3.new(-2, 0, 1.5), Vector3.new(1, 0, 2.2) } do
		standing(pic, "PicnicCushion", Vector3.new(2, 0.5, 2), p.X + off.X, 0.12, p.Z + off.Z, P.Teal, {
			className = "Seat",
			canTouch = true,
			material = Enum.Material.Fabric,
		})
	end
end

local function lanternStand(root: Model): ProximityPrompt
	local m = CityParts.model(root, "LanternStand")
	local s = Spec.LANTERN_STAND
	-- The stand faces +Z, toward the walkway.
	standing(m, "StandCounter", Vector3.new(6, 3, 2), s.X, 0, s.Z, P.Night)
	standing(m, "StandTop", Vector3.new(6.4, 0.3, 2.4), s.X, 3, s.Z, C.Wood, trim())
	for _, dx in { -2.9, 2.9 } do
		standing(m, "StandPost", Vector3.new(0.4, 7.5, 0.4), s.X + dx, 0, s.Z - 1.3, C.Trunk)
	end
	standing(m, "StandRoof", Vector3.new(7, 0.4, 3.4), s.X, 7.5, s.Z - 0.3, P.Violet)
	local sign = standing(m, "StandSign", Vector3.new(6, 1.2, 0.3), s.X, 6.2, s.Z - 1.3, P.DomeWhite, trim())
	CityParts.sign(sign, Enum.NormalId.Back, "PAPER LANTERNS", P.Night)
	-- Three paper lanterns on the counter.
	for j = -1, 1 do
		local lamp = standing(
			m,
			"DisplayLantern",
			Vector3.new(1, 1.3, 1),
			s.X + j * 1.8,
			3.3,
			s.Z,
			if j == 0 then P.PaperWarm else Color3.fromRGB(255, 150, 120),
			{ material = Enum.Material.Neon, canCollide = false, castShadow = false }
		)
		if j == 0 then
			nightLight(lamp, Color3.fromRGB(255, 190, 120), 12, 1)
		end
	end
	local anchor = standing(m, "StandPromptSpot", Vector3.new(1, 1, 1), s.X, 3.3, s.Z + 1.4, C.Dark, {
		transparency = 1,
		canCollide = false,
		castShadow = false,
	})
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "ReleaseLantern"
	prompt.ActionText = "Release a lantern"
	prompt.ObjectText = "Paper lantern"
	prompt.KeyboardKeyCode = Enum.KeyCode.E
	prompt.HoldDuration = 0.4
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = anchor
	return prompt
end

---------------------------------------------------------------------------

export type Built = {
	model: Model,
	telescopePrompt: ProximityPrompt,
	lanternPrompt: ProximityPrompt,
	beaconCore: BasePart,
}

function StarHill.build(root: Model): Built
	walkway(root)
	hill(root)
	local _, core = observatory(root)
	local telescopePrompt = telescope(root)
	campfire(root)
	hangouts(root)
	local lanternPrompt = lanternStand(root)
	return {
		model = root,
		telescopePrompt = telescopePrompt,
		lanternPrompt = lanternPrompt,
		beaconCore = core,
	}
end

return StarHill
