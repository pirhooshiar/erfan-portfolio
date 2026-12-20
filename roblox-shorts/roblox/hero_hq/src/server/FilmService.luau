--[[
	FilmService
	-----------
	Server side of the scripted film scenes (Part 1 of the hero series).

	The scenes themselves run on the director's own client (smooth, every
	frame, nothing replicated). This module only does what the server must:

	  * Access: Studio, or the owner in a live server (FilmConfig.mayDirect).
	    Every remote call is checked and rate limited.
	  * Actor templates: copies of the four real NPC rigs (cleaned: no prompts,
	    no bubbles, no name tags) plus side characters and crowd extras built
	    with RigBuilder. They live in ReplicatedStorage.FilmActors, which is
	    never rendered; the director's client clones them into a scene and
	    destroys the clones afterwards. The real NPCs are never touched.
	  * World state: workspace "FilmScene" (true while a scene runs) and
	    "FilmWheelAngle" (holds the Ferris wheel still for wheel scenes).
	    Both are reset on "finish", when the director leaves, and by a
	    watchdog if a scene never reports back.

	Remotes (created here, in ReplicatedStorage.FilmRemotes):
	  FilmRequest (RemoteFunction)  "prepare"            -> true / false, reason
	  FilmSignal  (RemoteEvent)     "begin", { scene, seconds, wheel }
	                                "finish"
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local FilmConfig = require(ReplicatedStorage:WaitForChild("FilmSet"):WaitForChild("FilmConfig"))
local Layout = require(ReplicatedStorage.Shared.Layout)
local RateLimiter = require(script.Parent.RateLimiter)
local RigBuilder = require(script.Parent.RigBuilder)

local C = Layout.Colors
local FilmService = {}

-- Generous enough for the F2 run (two signals per scene), tight enough to stop spam.
local limiter = RateLimiter.new(40, 10, 0.05)

local state = {
	active = false,
	directorId = 0,
	deadline = 0,
}

---------------------------------------------------------------------------
-- Access
---------------------------------------------------------------------------

local function allowed(player: Player): boolean
	if not FilmConfig.mayDirect(player.UserId, RunService:IsStudio()) then
		return false
	end
	local ok = limiter:check(player.UserId)
	return ok
end

---------------------------------------------------------------------------
-- World state
---------------------------------------------------------------------------

local function reset(reason: string?)
	workspace:SetAttribute(FilmConfig.SCENE_ATTRIBUTE, false)
	workspace:SetAttribute(FilmConfig.WHEEL_ATTRIBUTE, nil)
	if state.active and reason then
		print("[FilmService] Scene reset: " .. reason)
	end
	state.active = false
	state.directorId = 0
	state.deadline = 0
end

local function begin(player: Player, info: any)
	if type(info) ~= "table" then
		return
	end
	local seconds = tonumber(info.seconds) or 0
	if seconds ~= seconds then -- NaN
		return
	end
	seconds = math.clamp(seconds, 1, 120)
	state.active = true
	state.directorId = player.UserId
	state.deadline = os.clock() + seconds + FilmConfig.WATCHDOG_GRACE
	workspace:SetAttribute(FilmConfig.SCENE_ATTRIBUTE, true)
	if info.wheel == true then
		workspace:SetAttribute(FilmConfig.WHEEL_ATTRIBUTE, FilmConfig.WHEEL_HOLD_ANGLE)
	else
		workspace:SetAttribute(FilmConfig.WHEEL_ATTRIBUTE, nil)
	end
end

---------------------------------------------------------------------------
-- Actor templates
---------------------------------------------------------------------------

local templatesReady = false

local function templateFolder(): Folder
	local folder = ReplicatedStorage:FindFirstChild(FilmConfig.TEMPLATE_FOLDER)
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = FilmConfig.TEMPLATE_FOLDER
		folder.Parent = ReplicatedStorage
	end
	return folder :: Folder
end

-- Makes a rig safe to use as a scene actor: no prompts, no bubbles, no scripts,
-- no name tag, nothing that collides or can be clicked.
local function cleanActor(model: Model, actorName: string)
	model.Name = actorName
	for _, d in model:GetDescendants() do
		if d:IsA("ProximityPrompt") or d:IsA("BillboardGui") or d:IsA("LuaSourceContainer") then
			d:Destroy()
		end
	end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.CanCollide = false
			d.CanTouch = false
			d.CanQuery = false
			d.Anchored = d.Name == "HumanoidRootPart"
		end
	end
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		humanoid.NameDisplayDistance = 0
		humanoid.HealthDisplayDistance = 0
		humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
		if not humanoid:FindFirstChildOfClass("Animator") then
			Instance.new("Animator").Parent = humanoid
		end
	end
	model:SetAttribute("FilmActor", actorName)
end

local function tuft(rig, name: string, size: Vector3, pos: Vector3, color: Color3, rot: Vector3?)
	local r = rot or Vector3.zero
	rig:add("Head", {
		name = name,
		size = size,
		offset = CFrame.new(pos) * CFrame.Angles(r.X, r.Y, r.Z),
		color = color,
	})
end

type PersonSpec = {
	scale: number,
	skin: Color3,
	shirt: Color3,
	sleeves: Color3?, -- arm colour (default: shirt)
	pants: Color3,
	hair: Color3,
	style: string, -- "short" | "long" | "ponytail" | "bald" | "cap" | "bun"
	shoes: Color3?,
}

-- A simple townsperson built with RigBuilder.
local function person(name: string, spec: PersonSpec)
	local s = spec.scale
	local arms = spec.sleeves or spec.shirt
	local rig = RigBuilder.new(name, CFrame.new(0, 3 * s, 0), {
		scale = s,
		colors = {
			head = spec.skin,
			torso = spec.shirt,
			leftArm = arms,
			rightArm = arms,
			leftLeg = spec.pants,
			rightLeg = spec.pants,
		},
	})
	local hair = spec.hair
	if spec.style == "bald" then
		tuft(rig, "HairSideL", Vector3.new(0.25, 0.45, 0.9), Vector3.new(-0.62, 0.15, 0.15), hair)
		tuft(rig, "HairSideR", Vector3.new(0.25, 0.45, 0.9), Vector3.new(0.62, 0.15, 0.15), hair)
		tuft(rig, "HairBack", Vector3.new(1.3, 0.45, 0.3), Vector3.new(0, 0.1, 0.52), hair)
	else
		tuft(rig, "HairCap", Vector3.new(1.3, 0.35, 1.3), Vector3.new(0, 0.55, 0.05), hair)
		tuft(rig, "HairBack", Vector3.new(1.3, 0.6, 0.3), Vector3.new(0, 0.25, 0.52), hair)
	end
	if spec.style == "long" then
		tuft(rig, "HairLong", Vector3.new(1.3, 1.3, 0.3), Vector3.new(0, -0.25, 0.55), hair)
		tuft(rig, "LockL", Vector3.new(0.25, 0.9, 0.5), Vector3.new(-0.62, 0, 0.1), hair)
		tuft(rig, "LockR", Vector3.new(0.25, 0.9, 0.5), Vector3.new(0.62, 0, 0.1), hair)
	elseif spec.style == "ponytail" then
		tuft(
			rig,
			"Ponytail",
			Vector3.new(0.4, 1.1, 0.4),
			Vector3.new(0, 0.05, 0.85),
			hair,
			Vector3.new(math.rad(20), 0, 0)
		)
	elseif spec.style == "bun" then
		rig:add("Head", {
			name = "Bun",
			shape = Enum.PartType.Ball,
			size = Vector3.new(0.6, 0.6, 0.6),
			offset = CFrame.new(0, 0.8, 0.35),
			color = hair,
		})
	elseif spec.style == "cap" then
		tuft(rig, "Brim", Vector3.new(1.3, 0.1, 0.6), Vector3.new(0, 0.55, -0.75), hair)
	end
	local shoes = spec.shoes or Color3.fromRGB(235, 235, 240)
	for _, leg in { "Left Leg", "Right Leg" } do
		rig:add(leg, {
			name = "Shoe",
			size = Vector3.new(1.06, 0.4, 1.2),
			offset = CFrame.new(0, -0.82, -0.08),
			color = shoes,
		})
	end
	return rig
end

local SKINS = {
	C.SkinPeach,
	C.SkinPale,
	C.SkinWarm,
	Color3.fromRGB(150, 100, 70), -- brown
	Color3.fromRGB(200, 150, 112), -- tan
	Color3.fromRGB(110, 72, 50), -- deep brown
}

-- Muted pastels, so the leads and the side characters' signature colours pop.
-- (No red, gold, gray, purple, orange, lime, teal, cyan or brown here.)
local CROWD_SHIRTS = {
	Color3.fromRGB(168, 198, 232), -- powder blue
	Color3.fromRGB(196, 228, 206), -- pale mint
	Color3.fromRGB(240, 196, 206), -- blush
	Color3.fromRGB(240, 230, 204), -- cream
	Color3.fromRGB(222, 204, 166), -- sand
	Color3.fromRGB(176, 186, 226), -- periwinkle
	Color3.fromRGB(198, 214, 178), -- sage
	Color3.fromRGB(216, 172, 182), -- dusty rose
	Color3.fromRGB(150, 172, 204), -- denim blue
	Color3.fromRGB(226, 218, 200), -- oatmeal
}
local CROWD_PANTS = {
	Color3.fromRGB(70, 84, 120),
	Color3.fromRGB(196, 178, 140),
	Color3.fromRGB(96, 112, 150),
	Color3.fromRGB(78, 82, 96),
}
local CROWD_HAIR = {
	Color3.fromRGB(30, 26, 28),
	Color3.fromRGB(84, 56, 36),
	Color3.fromRGB(130, 90, 56),
	Color3.fromRGB(150, 70, 40),
	Color3.fromRGB(220, 190, 130),
	Color3.fromRGB(210, 210, 214),
}
local CROWD_STYLES = { "short", "long", "ponytail", "short", "bun", "cap" }

-- Side characters (one job, one signature colour each).
local SIDE_BUILDERS: { [string]: () -> Model } = {
	Grandpa = function()
		local cardigan = Color3.fromRGB(146, 86, 200) -- purple
		local rig = person("Grandpa", {
			scale = 1,
			skin = C.SkinPeach,
			shirt = cardigan,
			pants = Color3.fromRGB(176, 160, 128),
			hair = Color3.fromRGB(236, 236, 240),
			style = "bald",
			shoes = Color3.fromRGB(96, 70, 50),
		})
		-- Cardigan front: a lighter shirt strip and three buttons.
		rig:add("Torso", {
			name = "ShirtStrip",
			size = Vector3.new(0.5, 1.9, 0.06),
			offset = CFrame.new(0, 0, -0.52),
			color = Color3.fromRGB(240, 236, 226),
		})
		for i, y in { 0.5, 0, -0.5 } do
			rig:add("Torso", {
				name = "Button" .. i,
				size = Vector3.new(0.14, 0.14, 0.06),
				offset = CFrame.new(0.32, y, -0.54),
				color = C.White,
			})
		end
		-- Round glasses (two dark rims and a bridge).
		for _, x in { -0.28, 0.28 } do
			rig:add("Head", {
				name = "GlassRim",
				size = Vector3.new(0.32, 0.26, 0.04),
				offset = CFrame.new(x, 0.12, -0.64),
				color = C.Dark,
				transparency = 0.15,
			})
		end
		return rig.model
	end,
	CrossingGuard = function()
		local vest = Color3.fromRGB(255, 140, 26) -- orange
		local rig = person("CrossingGuard", {
			scale = 1,
			skin = Color3.fromRGB(150, 100, 70),
			shirt = vest,
			sleeves = Color3.fromRGB(46, 58, 96),
			pants = Color3.fromRGB(46, 58, 96),
			hair = Color3.fromRGB(46, 58, 96), -- navy cap
			style = "cap",
			shoes = Color3.fromRGB(30, 30, 34),
		})
		for _, y in { 0.35, -0.35 } do
			rig:add("Torso", {
				name = "VestStripe",
				size = Vector3.new(2.04, 0.16, 1.04),
				offset = CFrame.new(0, y, 0),
				color = Color3.fromRGB(230, 232, 236),
			})
		end
		return rig.model
	end,
	SpoilerKid = function()
		local tee = Color3.fromRGB(150, 220, 70) -- lime
		local rig = person("SpoilerKid", {
			scale = 0.8,
			skin = C.SkinPale,
			shirt = tee,
			sleeves = C.SkinPale,
			pants = Color3.fromRGB(70, 84, 120),
			hair = Color3.fromRGB(150, 90, 50),
			style = "short",
		})
		for _, arm in { "Left Arm", "Right Arm" } do
			rig:add(arm, {
				name = "Sleeve",
				size = Vector3.new(1.06, 0.6, 1.06),
				offset = CFrame.new(0, 0.7, 0),
				color = tee,
			})
		end
		-- Phone in the right hand (plain, glowing screen, no text).
		rig:add("Right Arm", {
			name = "Phone",
			size = Vector3.new(0.5, 0.8, 0.12),
			offset = CFrame.new(0, -1.15, -0.55),
			color = Color3.fromRGB(28, 30, 38),
		})
		rig:add("Right Arm", {
			name = "PhoneGlow",
			size = Vector3.new(0.42, 0.7, 0.04),
			offset = CFrame.new(0, -1.15, -0.63),
			color = Color3.fromRGB(170, 220, 255),
			material = Enum.Material.Neon,
		})
		-- Popcorn bucket in the left hand.
		rig:add("Left Arm", {
			name = "PopcornBucket",
			size = Vector3.new(0.9, 1, 0.9),
			offset = CFrame.new(0, -1.3, -0.5),
			color = Color3.fromRGB(110, 170, 240),
		})
		rig:add("Left Arm", {
			name = "Popcorn",
			shape = Enum.PartType.Ball,
			size = Vector3.new(0.95, 0.6, 0.95),
			offset = CFrame.new(0, -0.75, -0.5),
			color = Color3.fromRGB(255, 244, 196),
		})
		return rig.model
	end,
	HeadbandGirl = function()
		local teal = Color3.fromRGB(32, 164, 160) -- teal outfit
		local rig = person("HeadbandGirl", {
			scale = 0.82,
			skin = Color3.fromRGB(150, 100, 70),
			shirt = teal,
			pants = Color3.fromRGB(24, 128, 126),
			hair = Color3.fromRGB(40, 28, 24),
			style = "long",
			shoes = C.White,
		})
		rig:add("Head", {
			name = "Headband",
			size = Vector3.new(1.36, 0.22, 1.36),
			offset = CFrame.new(0, 0.5, 0.02),
			color = Color3.fromRGB(255, 240, 80), -- lemon yellow
		})
		return rig.model
	end,
	Jogger = function()
		local cyan = Color3.fromRGB(60, 200, 232)
		local rig = person("Jogger", {
			scale = 1,
			skin = Color3.fromRGB(200, 150, 112),
			shirt = cyan,
			pants = cyan,
			hair = Color3.fromRGB(30, 26, 28),
			style = "short",
			shoes = C.White,
		})
		rig:add("Head", {
			name = "Sweatband",
			size = Vector3.new(1.34, 0.2, 1.34),
			offset = CFrame.new(0, 0.32, 0.02),
			color = C.White,
		})
		return rig.model
	end,
	BooedMan = function()
		local coat = Color3.fromRGB(126, 84, 52) -- brown coat
		local rig = person("BooedMan", {
			scale = 1,
			skin = C.SkinPeach,
			shirt = coat,
			pants = Color3.fromRGB(90, 64, 44),
			hair = Color3.fromRGB(84, 56, 36),
			style = "short",
			shoes = Color3.fromRGB(60, 40, 28),
		})
		rig:add("Torso", {
			name = "CoatTail",
			size = Vector3.new(2.06, 0.7, 1.06),
			offset = CFrame.new(0, -1.25, 0),
			color = coat,
		})
		return rig.model
	end,
}

-- Copies a real NPC rig. Falls back to building it from the NPC definitions
-- (without touching workspace.HeroNPCs) if it is not in the world.
local function copyNpc(displayName: string, npcId: string): Model?
	local folder = workspace:FindFirstChild("HeroNPCs")
	local real = folder and folder:FindFirstChild(displayName)
	if real and real:IsA("Model") then
		local ok, copy = pcall(function()
			return real:Clone()
		end)
		if ok and copy then
			return copy
		end
	end
	local ok, NPCs = pcall(require, script.Parent.NPCs)
	if not ok then
		return nil
	end
	for _, def in NPCs.defs do
		if def.id == npcId then
			local rig = RigBuilder.new(def.displayName, CFrame.new(0, 3 * def.scale, 0), {
				scale = def.scale,
				colors = def.colors,
			})
			def.dress(rig)
			return rig.model
		end
	end
	return nil
end

-- Kai's real NPC has his foam-finger arm raised; scene actors start with it down.
local function lowerKaiArm(model: Model)
	local torso = model:FindFirstChild("Torso")
	local shoulder = torso and torso:FindFirstChild("Right Shoulder")
	if shoulder and shoulder:IsA("Motor6D") and model:GetAttribute("ArmRaised") then
		shoulder.C0 = shoulder.C0 * CFrame.Angles(0, 0, math.rad(-165))
		model:SetAttribute("ArmRaised", nil)
	end
end

-- Max's scene rig gets a thumb resting on the gold button, and the counter
-- starts at the number from the script (4,812).
local function dressMaxGlove(model: Model)
	local arm = model:FindFirstChild("Right Arm") :: BasePart?
	if not arm then
		return
	end
	local glove = model:FindFirstChild("Glove") :: BasePart?
	if not glove then
		glove = Instance.new("Part")
		local g = glove :: Part
		g.Name = "Glove"
		g.Size = Vector3.new(1.2, 0.95, 1.2)
		g.CFrame = arm.CFrame * CFrame.new(0, -0.58, 0)
		g.Color = Color3.fromRGB(255, 204, 64)
		g.Material = Enum.Material.Metal
		g.Parent = model
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = arm
		weld.Part1 = g
		weld.Parent = g
	end
	local function add(name: string, size: Vector3, offset: CFrame, color: Color3, material: Enum.Material?): Part
		local existing = model:FindFirstChild(name)
		if existing and existing:IsA("Part") then
			return existing
		end
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size
		p.CFrame = arm.CFrame * offset
		p.Color = color
		p.Material = material or Enum.Material.SmoothPlastic
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		p.Massless = true
		p.Parent = model
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = arm
		weld.Part1 = p
		weld.Parent = p
		return p
	end
	add(
		"GloveButton",
		Vector3.new(0.14, 0.28, 0.28),
		CFrame.new(0.64, -0.3, -0.25),
		Color3.fromRGB(255, 226, 90),
		Enum.Material.Neon
	)
	-- The thumb: a block resting on the button.
	add(
		"GloveThumb",
		Vector3.new(0.3, 0.32, 0.42),
		CFrame.new(0.72, -0.2, -0.32) * CFrame.Angles(0, 0, math.rad(-12)),
		Color3.fromRGB(250, 196, 56),
		Enum.Material.Metal
	)
	local screen = add("GloveCounter", Vector3.new(0.06, 0.38, 0.62), CFrame.new(0.63, -0.68, 0.1), C.Dark)
	local digits = screen:FindFirstChild("Digits", true)
	if not digits then
		local gui = Instance.new("SurfaceGui")
		gui.Face = Enum.NormalId.Right
		gui.LightInfluence = 0
		gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		gui.PixelsPerStud = 200
		gui.Parent = screen
		local label = Instance.new("TextLabel")
		label.Name = "Digits"
		label.Size = UDim2.fromScale(1, 1)
		label.BackgroundTransparency = 1
		label.Font = Enum.Font.Code
		label.TextScaled = true
		label.TextColor3 = Color3.fromRGB(255, 214, 80)
		label.Parent = gui
		digits = label
	end
	if digits and digits:IsA("TextLabel") then
		digits.Text = "4,812"
	end
end

local function buildTemplates()
	if templatesReady then
		return
	end
	local folder = templateFolder()
	local function put(name: string, model: Model?)
		if not model then
			warn("[FilmService] Could not build actor template " .. name)
			return
		end
		local old = folder:FindFirstChild(name)
		if old then
			old:Destroy()
		end
		cleanActor(model, name)
		model.Parent = folder
	end

	-- The leads (copies of the real NPC rigs).
	local kai = copyNpc("Kai", "Kai")
	if kai then
		lowerKaiArm(kai)
	end
	put("Kai", kai)
	local max = copyNpc("Max Shine", "MaxShine")
	if max then
		dressMaxGlove(max)
	end
	put("MaxShine", max)
	put("Gloom", copyNpc("Gloom", "Gloom"))
	put("Blokko", copyNpc("Blokko", "Blokko"))

	-- Side characters.
	for name, build in SIDE_BUILDERS do
		local ok, model = pcall(build)
		put(name, if ok then model else nil)
		if not ok then
			warn("[FilmService] " .. name .. ": " .. tostring(model))
		end
	end

	-- 16 crowd extras: 8 adults (A1..A8) and 8 kids (K1..K8), varied colours.
	local rng = Random.new(2612)
	for i = 1, 16 do
		local kid = i > 8
		local name = (if kid then "ExtraK" else "ExtraA") .. tostring(if kid then i - 8 else i)
		local ok, rig = pcall(person, name, {
			scale = if kid then 0.8 else 1,
			skin = SKINS[(i * 5) % #SKINS + 1],
			shirt = CROWD_SHIRTS[(i * 3) % #CROWD_SHIRTS + 1],
			pants = CROWD_PANTS[i % #CROWD_PANTS + 1],
			hair = CROWD_HAIR[rng:NextInteger(1, #CROWD_HAIR)],
			style = CROWD_STYLES[(i * 7) % #CROWD_STYLES + 1],
		})
		put(name, if ok then rig.model else nil)
	end

	folder:SetAttribute("Ready", true)
	templatesReady = true
end

---------------------------------------------------------------------------
-- Remotes
---------------------------------------------------------------------------

local function makeRemotes(): (RemoteFunction, RemoteEvent)
	local folder = ReplicatedStorage:FindFirstChild(FilmConfig.REMOTE_FOLDER)
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = FilmConfig.REMOTE_FOLDER
		folder.Parent = ReplicatedStorage
	end
	local request = folder:FindFirstChild(FilmConfig.REQUEST_NAME)
	if not request then
		request = Instance.new("RemoteFunction")
		request.Name = FilmConfig.REQUEST_NAME
		request.Parent = folder
	end
	local signal = folder:FindFirstChild(FilmConfig.SIGNAL_NAME)
	if not signal then
		signal = Instance.new("RemoteEvent")
		signal.Name = FilmConfig.SIGNAL_NAME
		signal.Parent = folder
	end
	return request :: RemoteFunction, signal :: RemoteEvent
end

function FilmService.init()
	reset()
	local request, signal = makeRemotes()

	request.OnServerInvoke = function(player: Player, op: any)
		if not allowed(player) then
			return false, "not allowed"
		end
		if op == "prepare" then
			local ok, err = pcall(buildTemplates)
			if not ok then
				warn("[FilmService] Template build failed: " .. tostring(err))
				return false, "template build failed"
			end
			return true, "ready"
		end
		return false, "unknown request"
	end

	signal.OnServerEvent:Connect(function(player: Player, op: any, info: any)
		if not allowed(player) then
			return
		end
		if op == "begin" then
			begin(player, info)
		elseif op == "finish" then
			reset(nil)
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		limiter:clear(player.UserId)
		if state.active and state.directorId == player.UserId then
			reset("director left")
		end
	end)

	-- Watchdog: a scene that never said "finish" (crash, disconnect) is reset.
	RunService.Heartbeat:Connect(function()
		if state.active and os.clock() > state.deadline then
			reset("watchdog")
		end
	end)
end

return FilmService
