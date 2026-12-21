--[[
	GlowQuests (client)
	-------------------
	Everything the player sees of Glow Quests:
	  * their own Cheer Stars (spinning gold stars; only this player sees them),
	  * the next quest item, with a gold "!" marker you can see through walls,
	  * the two hidden collectibles (no marker; you have to find them),
	  * "!" markers over NPCs that have something for you,
	  * the Glow bar (bottom centre), the quest tracker (right side),
	    quest cards, "+Glow" pops and the level-up banner,
	  * the giant-screen flicker easter egg.

	The client never decides a reward. It only tells the server "I reached
	star 7" (or an item / secret) and shows what the server answers.
	No text input here; the code box in the HUD is the only one.
]]

local Debris = game:GetService("Debris")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Geometry = require(Shared:WaitForChild("Geometry"))
local Glow = require(Shared:WaitForChild("Glow"))
local Quests = require(Shared:WaitForChild("Quests"))
local QuestSpots = require(Shared:WaitForChild("QuestSpots"))

local player = Players.LocalPlayer

local remotesFolder = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("GlowQuests", 60)
if not remotesFolder then
	warn("[GlowQuests] GlowService is not running; Glow Quests are off.")
	return
end
local glowRequest = remotesFolder:WaitForChild("GlowRequest") :: RemoteEvent
local glowEvent = remotesFolder:WaitForChild("GlowEvent") :: RemoteEvent
local getGlowState = remotesFolder:WaitForChild("GetGlowState") :: RemoteFunction

-- Palette (matches the HUD; more UI colours are with the HUD section below).
local GOLD = Color3.fromRGB(255, 196, 46)
local GOLD_LIGHT = Color3.fromRGB(255, 232, 140)
local DARK = Color3.fromRGB(32, 34, 46)
local WHITE = Color3.fromRGB(255, 255, 255)
local GREEN = Color3.fromRGB(70, 200, 110)
local MUTED = Color3.fromRGB(90, 90, 110)
local FONT = Enum.Font.FredokaOne
local SPARKLE_TEXTURE = "rbxasset://textures/particles/sparkles_main.dds"
local PING_SOUND = "rbxasset://sounds/electronicpingshort.wav"

local STAR_TOUCH = 4.5
local ITEM_TOUCH = 5
local PENDING_SECONDS = 3
local ANIMATE_DISTANCE = 180

---------------------------------------------------------------------------
-- State from the server
---------------------------------------------------------------------------

type QuestState = { step: number, done: boolean, unlocked: boolean }
local state = {
	ready = false,
	glow = 0,
	quests = {} :: { [string]: QuestState },
	found = {} :: { [string]: boolean },
	daily = { streak = 0, ready = false },
}

local starReadyAt: { [number]: number } = {}
local starPendingUntil: { [number]: number } = {}
local itemPendingUntil: { [string]: number } = {}
local secretPendingUntil: { [string]: number } = {}

---------------------------------------------------------------------------
-- Small helpers
---------------------------------------------------------------------------

local function getRoot(): BasePart?
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if root and root:IsA("BasePart") then
		return root
	end
	return nil
end

local function playPing(speed: number, volume: number?)
	local sound = Instance.new("Sound")
	sound.SoundId = PING_SOUND
	sound.Volume = volume or 0.45
	sound.PlaybackSpeed = speed
	sound.Parent = SoundService
	SoundService:PlayLocalSound(sound)
	Debris:AddItem(sound, 3)
end

local worldFolder = Instance.new("Folder")
worldFolder.Name = "HeroHQ_MyGlowQuests" -- client-only: other players never see these
worldFolder.Parent = workspace

type PartSpec = {
	size: Vector3,
	cframe: CFrame,
	color: Color3,
	material: Enum.Material?,
	shape: Enum.PartType?,
	className: string?,
	transparency: number?,
}

local function addPart(model: Model, spec: PartSpec): BasePart
	local part = Instance.new(spec.className or "Part") :: BasePart
	part.Size = spec.size
	part.CFrame = spec.cframe
	part.Color = spec.color
	part.Material = spec.material or Enum.Material.SmoothPlastic
	if spec.shape and part:IsA("Part") then
		part.Shape = spec.shape
	end
	part.Transparency = spec.transparency or 0
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Parent = model
	return part
end

-- An invisible centre part that carries lights, sparkles and markers.
local function addCore(model: Model, glowColor: Color3?, sparkleRate: number?): BasePart
	local core = addPart(model, {
		size = Vector3.new(0.2, 0.2, 0.2),
		cframe = CFrame.new(),
		color = WHITE,
		transparency = 1,
	})
	core.Name = "Core"
	model.PrimaryPart = core
	if glowColor then
		local light = Instance.new("PointLight")
		light.Color = glowColor
		light.Brightness = 1.2
		light.Range = 8
		light.Shadows = false
		light.Parent = core
	end
	if sparkleRate and sparkleRate > 0 then
		local sparkles = Instance.new("ParticleEmitter")
		sparkles.Texture = SPARKLE_TEXTURE
		sparkles.Color = ColorSequence.new(glowColor or GOLD)
		sparkles.LightEmission = 1
		sparkles.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0),
			NumberSequenceKeypoint.new(0.4, 0.35),
			NumberSequenceKeypoint.new(1, 0),
		})
		sparkles.Lifetime = NumberRange.new(0.8, 1.4)
		sparkles.Speed = NumberRange.new(0.5, 1.5)
		sparkles.SpreadAngle = Vector2.new(180, 180)
		sparkles.Rate = sparkleRate
		sparkles.Parent = core
	end
	return core
end

local function starParts(model: Model, frame: CFrame, outer: number, inner: number, thick: number, color: Color3, mat)
	for _, spec in Geometry.star(frame, outer, inner, thick) do
		addPart(model, {
			className = spec.className,
			size = spec.size,
			cframe = spec.cframe,
			shape = spec.shape,
			color = color,
			material = mat,
		})
	end
end

-- A burst of sparkles and a little "+N" that floats up, at a world position.
local function burst(position: Vector3, color: Color3, label: string?, noSparks: boolean?)
	local holder = Instance.new("Part")
	holder.Anchored = true
	holder.CanCollide = false
	holder.CanQuery = false
	holder.CanTouch = false
	holder.Transparency = 1
	holder.Size = Vector3.new(0.2, 0.2, 0.2)
	holder.CFrame = CFrame.new(position)
	holder.Parent = worldFolder

	local emitter = Instance.new("ParticleEmitter")
	emitter.Texture = SPARKLE_TEXTURE
	emitter.Color = ColorSequence.new(color, WHITE)
	emitter.LightEmission = 1
	emitter.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0.6),
		NumberSequenceKeypoint.new(1, 0),
	})
	emitter.Lifetime = NumberRange.new(0.4, 0.8)
	emitter.Speed = NumberRange.new(6, 12)
	emitter.SpreadAngle = Vector2.new(180, 180)
	emitter.Drag = 4
	emitter.Rate = 0
	emitter.Parent = holder
	if not noSparks then
		emitter:Emit(26)
	end

	if label then
		local billboard = Instance.new("BillboardGui")
		billboard.Size = UDim2.fromOffset(120, 50)
		billboard.StudsOffset = Vector3.new(0, 1, 0)
		billboard.AlwaysOnTop = true
		billboard.LightInfluence = 0
		billboard.Parent = holder
		local text = Instance.new("TextLabel")
		text.Size = UDim2.fromScale(1, 1)
		text.BackgroundTransparency = 1
		text.Font = FONT
		text.TextScaled = true
		text.TextColor3 = GOLD
		text.TextStrokeColor3 = DARK
		text.TextStrokeTransparency = 0
		text.Text = label
		text.Parent = billboard
		TweenService:Create(billboard, TweenInfo.new(1.1, Enum.EasingStyle.Quad), {
			StudsOffset = Vector3.new(0, 4, 0),
		}):Play()
		TweenService:Create(text, TweenInfo.new(0.5, Enum.EasingStyle.Quad, Enum.EasingDirection.In, 0, false, 0.6), {
			TextTransparency = 1,
			TextStrokeTransparency = 1,
		}):Play()
	end
	Debris:AddItem(holder, 1.6)
end

-- A gold "!" that shows through walls, so kids can always find the next item.
local function addMarker(core: BasePart, color: Color3)
	local billboard = Instance.new("BillboardGui")
	billboard.Name = "Marker"
	billboard.Size = UDim2.fromOffset(44, 44)
	billboard.StudsOffset = Vector3.new(0, 3, 0)
	billboard.AlwaysOnTop = true
	billboard.LightInfluence = 0
	billboard.MaxDistance = 1000
	billboard.Parent = core
	local bubble = Instance.new("TextLabel")
	bubble.Name = "Bubble"
	bubble.AnchorPoint = Vector2.new(0.5, 0.5)
	bubble.Position = UDim2.fromScale(0.5, 0.5)
	bubble.Size = UDim2.fromScale(1, 1)
	bubble.BackgroundColor3 = color
	bubble.Font = FONT
	bubble.TextScaled = true
	bubble.TextColor3 = DARK
	bubble.Text = "!"
	bubble.Parent = billboard
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = bubble
	local stroke = Instance.new("UIStroke")
	stroke.Color = DARK
	stroke.Thickness = 3
	stroke.Parent = bubble
end

---------------------------------------------------------------------------
-- Cheer Stars
---------------------------------------------------------------------------

type Spinner = { model: Model, base: Vector3, phase: number, spin: boolean }
local stars: { [number]: Spinner } = {}

local function buildStar(position: Vector3): Model
	local model = Instance.new("Model")
	model.Name = "CheerStar"
	starParts(model, CFrame.new(), 1.25, 0.5, 0.35, GOLD, Enum.Material.Neon)
	addCore(model, GOLD, 2)
	model:PivotTo(CFrame.new(position))
	return model
end

for id, position in QuestSpots.stars do
	local model = buildStar(position)
	model.Parent = worldFolder
	stars[id] = { model = model, base = position, phase = id * 0.7, spin = true }
end

local function starVisible(id: number, now: number): boolean
	return now >= (starReadyAt[id] or 0) and now >= (starPendingUntil[id] or 0)
end

---------------------------------------------------------------------------
-- Quest items and hidden collectibles
---------------------------------------------------------------------------

local function buildFoamFinger(): Model
	local model = Instance.new("Model")
	local red = Color3.fromRGB(232, 40, 52)
	addPart(model, { size = Vector3.new(1.3, 1.1, 0.6), cframe = CFrame.new(0, -0.3, 0), color = red })
	addPart(model, { size = Vector3.new(0.45, 1.5, 0.45), cframe = CFrame.new(0, 0.95, 0), color = red })
	addPart(model, {
		size = Vector3.new(0.35, 0.6, 0.35),
		cframe = CFrame.new(0.75, -0.1, 0) * CFrame.Angles(0, 0, math.rad(-30)),
		color = red,
	})
	addPart(model, { size = Vector3.new(0.6, 0.35, 0.62), cframe = CFrame.new(0, -0.3, 0), color = WHITE })
	addCore(model, Color3.fromRGB(255, 120, 120), 3)
	return model
end

local function buildBolt(sparkleRate: number): Model
	local model = Instance.new("Model")
	local steel = Color3.fromRGB(150, 152, 162)
	addPart(model, {
		size = Vector3.new(0.35, 0.9, 0.9),
		cframe = CFrame.new(0.5, 0, 0),
		color = steel,
		material = Enum.Material.Metal,
		shape = Enum.PartType.Cylinder,
	})
	addPart(model, {
		size = Vector3.new(1.2, 0.4, 0.4),
		cframe = CFrame.new(-0.2, 0, 0),
		color = Color3.fromRGB(120, 122, 132),
		material = Enum.Material.Metal,
		shape = Enum.PartType.Cylinder,
	})
	addCore(model, if sparkleRate > 1 then GOLD else nil, sparkleRate)
	return model
end

local function buildClickButton(): Model
	local model = Instance.new("Model")
	local upright = CFrame.Angles(0, 0, math.rad(90))
	addPart(model, {
		size = Vector3.new(0.4, 1.4, 1.4),
		cframe = CFrame.new(0, -0.2, 0) * upright,
		color = GOLD,
		material = Enum.Material.Metal,
		shape = Enum.PartType.Cylinder,
	})
	addPart(model, {
		size = Vector3.new(0.35, 0.9, 0.9),
		cframe = CFrame.new(0, 0.15, 0) * upright,
		color = Color3.fromRGB(255, 70, 70),
		material = Enum.Material.Neon,
		shape = Enum.PartType.Cylinder,
	})
	addCore(model, Color3.fromRGB(255, 120, 120), 3)
	return model
end

local function buildScreenSpot(): Model
	local model = Instance.new("Model")
	local radius = QuestSpots.VISIT_RADIUS * 0.6
	local upright = CFrame.Angles(0, 0, math.rad(90))
	addPart(model, {
		size = Vector3.new(0.15, radius * 2, radius * 2),
		cframe = upright,
		color = GOLD,
		material = Enum.Material.Neon,
		shape = Enum.PartType.Cylinder,
		transparency = 0.55,
	})
	addPart(model, {
		size = Vector3.new(14, radius * 1.4, radius * 1.4),
		cframe = CFrame.new(0, 7, 0) * upright,
		color = GOLD_LIGHT,
		material = Enum.Material.Neon,
		shape = Enum.PartType.Cylinder,
		transparency = 0.88,
	})
	addCore(model, GOLD, 4)
	return model
end

local itemBuilders = {
	FoamFinger = buildFoamFinger,
	Bolt = function()
		return buildBolt(3)
	end,
	ClickButton = buildClickButton,
	ScreenSpot = buildScreenSpot,
}

type ActiveItem = { key: string, spinner: Spinner, visit: boolean }
local activeItems: { [string]: ActiveItem } = {} -- by questId
local itemSpinners: { Spinner } = {}

local function rebuildSpinnerList()
	table.clear(itemSpinners)
	for _, item in activeItems do
		table.insert(itemSpinners, item.spinner)
	end
end

local function refreshQuestItems()
	for _, quest in Quests.list do
		local q = state.quests[quest.id]
		local spots = QuestSpots.items[quest.id]
		local wanted: string? = nil
		if q and spots and q.unlocked and not q.done and q.step >= 1 and q.step <= quest.count then
			wanted = quest.id .. ":" .. q.step
		end
		local current = activeItems[quest.id]
		if current and current.key ~= wanted then
			current.spinner.model:Destroy()
			activeItems[quest.id] = nil
			current = nil
		end
		if wanted and not current and spots then
			local position = spots[q.step]
			local builder = itemBuilders[quest.item]
			if position and builder then
				local model = builder()
				model.Name = "QuestItem_" .. quest.id
				model:PivotTo(CFrame.new(position))
				addMarker(model.PrimaryPart :: BasePart, GOLD)
				model.Parent = worldFolder
				activeItems[quest.id] = {
					key = wanted,
					visit = quest.visit == true,
					spinner = { model = model, base = position, phase = 0, spin = not quest.visit },
				}
			end
		end
	end
	rebuildSpinnerList()
end

local secretModels: { [string]: Model } = {}

local function buildSecret(id: string, position: Vector3): Model?
	local model: Model
	if id == "GrayStar" then
		model = Instance.new("Model")
		-- A flat gray sticker, facing +Z (the back of the welcome sign).
		starParts(model, CFrame.new(), 0.7, 0.28, 0.06, Color3.fromRGB(128, 130, 138), Enum.Material.SmoothPlastic)
		addCore(model, nil, 0.6)
	elseif id == "LooseBolt" then
		model = buildBolt(0.6)
	else
		return nil
	end
	model.Name = "Secret_" .. id
	model:PivotTo(CFrame.new(position))
	return model
end

local function refreshSecrets()
	for id, secret in QuestSpots.secrets do
		local found = state.found[id] == true
		local model = secretModels[id]
		if found and model then
			model:Destroy()
			secretModels[id] = nil
		elseif not found and not model and state.ready then
			local newModel = buildSecret(id, secret.position)
			if newModel then
				newModel.Parent = worldFolder
				secretModels[id] = newModel
			end
		end
	end
end

---------------------------------------------------------------------------
-- The giant-screen easter egg: a gray thread flickers across it for 1 second.
---------------------------------------------------------------------------

local function flickerScreen()
	local world = workspace:FindFirstChild("Brightville")
	local screen = world and world:FindFirstChild("GiantScreen", true)
	local surface = screen and screen:FindFirstChildWhichIsA("SurfaceGui", true)
	if not surface then
		return
	end
	local overlay = Instance.new("Frame")
	overlay.Name = "GrayFlicker"
	overlay.Size = UDim2.fromScale(1, 1)
	overlay.BackgroundColor3 = Color3.fromRGB(70, 72, 82)
	overlay.BackgroundTransparency = 0.25
	overlay.BorderSizePixel = 0
	overlay.ZIndex = 50
	overlay.Parent = surface
	-- The gray thread: a wobbly line across the middle.
	local segments = 14
	for i = 0, segments - 1 do
		local bit = Instance.new("Frame")
		bit.BorderSizePixel = 0
		bit.BackgroundColor3 = Color3.fromRGB(190, 192, 200)
		bit.AnchorPoint = Vector2.new(0, 0.5)
		bit.Position = UDim2.fromScale(i / segments, 0.5 + math.sin(i * 1.3) * 0.08)
		bit.Size = UDim2.new(1 / segments + 0.01, 0, 0.03, 0)
		bit.Rotation = math.cos(i * 1.3) * 12
		bit.ZIndex = 51
		bit.Parent = overlay
	end
	task.spawn(function()
		local pattern = { 0.08, 0.06, 0.12, 0.05, 0.2, 0.07, 0.15, 0.27 } -- adds up to 1 second
		for _, wait in pattern do
			overlay.Visible = not overlay.Visible
			task.wait(wait)
		end
		overlay:Destroy()
	end)
	playPing(0.5, 0.35)
end

---------------------------------------------------------------------------
-- HUD: Glow bar, quest tracker, cards, pops, level-up
--
-- Same style as the HUD script: royal blue, sunny gold and white, rounded
-- panels, soft outlines, gentle gradients, FredokaOne. Same mobile scale
-- (never below 0.75; buttons are 60 units tall, so >= 45 px to tap).
-- Layout on a 667x375 phone (canvas ~889x423 units):
--   Glow bar   bottom centre, x 244..644, clear of the thumbstick (left) and
--              the jump button (canvas x >= ~760, bottom right)
--   tracker    top right under the city buttons, 220 wide, 1 quest on small
--              screens so it ends well above the jump button
--   cards      top centre, 400 wide, between the HUD column and the tracker
---------------------------------------------------------------------------

local ROYAL = Color3.fromRGB(45, 110, 220)
local ROYAL_DARK = Color3.fromRGB(24, 58, 150)
local NAVY = Color3.fromRGB(22, 32, 72)
local SKY = Color3.fromRGB(225, 236, 255)
local CLICK_SOUND = "rbxassetid://15675055424" -- "Roblox_UI_Cute_Pop", creator: Roblox (id 1)
local BUTTON_H = 60

local function tween(
	object: Instance,
	seconds: number,
	props: { [string]: any },
	style: Enum.EasingStyle?,
	dir: Enum.EasingDirection?
): Tween
	local t = TweenService:Create(
		object,
		TweenInfo.new(seconds, style or Enum.EasingStyle.Quad, dir or Enum.EasingDirection.Out),
		props
	)
	t:Play()
	return t
end

local function corner(parent: Instance, radius: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = parent
end

local function stroke(parent: Instance, color: Color3, thickness: number): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Thickness = thickness
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Parent = parent
	return s
end

local function gradient(parent: Instance, top: Color3, bottom: Color3, rotation: number?): UIGradient
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new(top, bottom)
	g.Rotation = rotation or 90
	g.Parent = parent
	return g
end

local function label(parent: Instance, props: { [string]: any }): TextLabel
	local l = Instance.new("TextLabel")
	l.BackgroundTransparency = 1
	l.Font = FONT
	l.TextScaled = true
	l.TextColor3 = WHITE
	for key, value in props do
		(l :: any)[key] = value
	end
	l.Parent = parent
	return l
end

local function playClick()
	local sound = Instance.new("Sound")
	sound.SoundId = CLICK_SOUND
	sound.Volume = 0.5
	sound.PlaybackSpeed = 0.95 + math.random() * 0.1
	sound.Parent = SoundService
	SoundService:PlayLocalSound(sound)
	Debris:AddItem(sound, 3)
end

-- Hover grows, press squishes, release pops back with a soft click.
local function juice(b: GuiButton)
	local scale = Instance.new("UIScale")
	scale.Parent = b
	local hovering = false
	b.MouseEnter:Connect(function()
		if UserInputService:GetLastInputType() ~= Enum.UserInputType.Touch then
			hovering = true
			tween(scale, 0.14, { Scale = 1.06 }, Enum.EasingStyle.Back)
		end
	end)
	b.MouseLeave:Connect(function()
		hovering = false
		tween(scale, 0.14, { Scale = 1 }, Enum.EasingStyle.Back)
	end)
	b.MouseButton1Down:Connect(function()
		tween(scale, 0.07, { Scale = 0.92 })
	end)
	b.MouseButton1Up:Connect(function()
		tween(scale, 0.2, { Scale = if hovering then 1.06 else 1 }, Enum.EasingStyle.Back)
	end)
	b.Activated:Connect(function()
		playClick()
		if UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
			hovering = false
			tween(scale, 0.2, { Scale = 1 }, Enum.EasingStyle.Back)
		end
	end)
end

local gui = Instance.new("ScreenGui")
gui.Name = "HeroHQ_Glow"
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.DisplayOrder = 2
gui.Parent = player:WaitForChild("PlayerGui")

local uiScale = Instance.new("UIScale")
uiScale.Parent = gui
local canvas = Vector2.new(1000, 640)
local compact = false
local onScaleChanged: (() -> ())? = nil

local function updateScale()
	local camera = workspace.CurrentCamera
	if not camera then
		return
	end
	local inset = GuiService:GetGuiInset()
	local size = camera.ViewportSize - Vector2.new(0, inset.Y)
	if size.X < 10 or size.Y < 10 then
		return
	end
	local scale = math.clamp(math.min(size.Y / 640, size.X / 1000), 0.75, 1.25)
	uiScale.Scale = scale
	canvas = size / scale
	local wasCompact = compact
	compact = canvas.Y < 520
	if wasCompact ~= compact and onScaleChanged then
		onScaleChanged()
	end
end

-- Glow bar (bottom centre, clear of the phone thumbstick and jump button).
local BAR_W, BAR_H = 400, 70
local TRACK_X, TRACK_Y, TRACK_H = 58, 32, 32

local bar = Instance.new("Frame")
bar.Name = "GlowBar"
bar.AnchorPoint = Vector2.new(0.5, 1)
bar.Position = UDim2.new(0.5, 0, 1, -14)
bar.Size = UDim2.fromOffset(BAR_W, BAR_H)
bar.BackgroundTransparency = 1
bar.Visible = false
bar.Parent = gui

-- Royal plate behind the bar.
local plate = Instance.new("Frame")
plate.Name = "Plate"
plate.Position = UDim2.fromOffset(28, 4)
plate.Size = UDim2.new(1, -28, 1, -4)
plate.BackgroundColor3 = ROYAL
plate.BackgroundTransparency = 0.05
plate.Parent = bar
corner(plate, 20)
stroke(plate, WHITE, 3)
gradient(plate, WHITE, Color3.fromRGB(150, 170, 220))

local badge = Instance.new("Frame")
badge.Name = "Level"
badge.AnchorPoint = Vector2.new(0.5, 0.5)
badge.Position = UDim2.fromOffset(BAR_H / 2, BAR_H / 2)
badge.Size = UDim2.fromOffset(BAR_H, BAR_H)
badge.BackgroundColor3 = GOLD
badge.ZIndex = 3
badge.Parent = bar
corner(badge, BAR_H / 2)
stroke(badge, WHITE, 4)
gradient(badge, WHITE, Color3.fromRGB(255, 190, 120))
local badgeAspect = Instance.new("UIAspectRatioConstraint")
badgeAspect.AspectRatio = 1
badgeAspect.Parent = badge
local badgeScale = Instance.new("UIScale")
badgeScale.Parent = badge
label(badge, {
	Position = UDim2.fromScale(0, 0.14),
	Size = UDim2.fromScale(1, 0.26),
	Text = "LV",
	TextColor3 = NAVY,
	ZIndex = 4,
})
local levelNumber = label(badge, {
	Position = UDim2.fromScale(0, 0.36),
	Size = UDim2.fromScale(1, 0.5),
	Text = "1",
	TextColor3 = NAVY,
	ZIndex = 4,
})

local levelName = label(bar, {
	Position = UDim2.fromOffset(TRACK_X + 18, 8),
	Size = UDim2.new(1, -TRACK_X - 120, 0, 20),
	Text = "PET GLOW",
	TextColor3 = WHITE,
	TextStrokeColor3 = NAVY,
	TextStrokeTransparency = 0.3,
	TextXAlignment = Enum.TextXAlignment.Left,
	ZIndex = 2,
})

local track = Instance.new("Frame")
track.Name = "Track"
track.Position = UDim2.fromOffset(TRACK_X, TRACK_Y)
track.Size = UDim2.new(1, -TRACK_X - 10, 0, TRACK_H)
track.BackgroundColor3 = NAVY
track.ClipsDescendants = true
track.ZIndex = 2
track.Parent = bar
corner(track, TRACK_H / 2)

local fill = Instance.new("Frame")
fill.Name = "Fill"
fill.Size = UDim2.fromScale(0, 1)
fill.BackgroundColor3 = WHITE
fill.BorderSizePixel = 0
fill.ZIndex = 2
fill.Parent = track
corner(fill, TRACK_H / 2)
gradient(fill, GOLD_LIGHT, GOLD)

-- A white shine that sweeps along the fill whenever Glow goes up.
local shine = Instance.new("Frame")
shine.Name = "Shine"
shine.Size = UDim2.fromScale(1, 1)
shine.BackgroundColor3 = WHITE
shine.BorderSizePixel = 0
shine.ZIndex = 2
shine.Parent = fill
corner(shine, TRACK_H / 2)
local shineGradient = Instance.new("UIGradient")
shineGradient.Transparency = NumberSequence.new({
	NumberSequenceKeypoint.new(0, 1),
	NumberSequenceKeypoint.new(0.45, 1),
	NumberSequenceKeypoint.new(0.5, 0.25),
	NumberSequenceKeypoint.new(0.55, 1),
	NumberSequenceKeypoint.new(1, 1),
})
shineGradient.Rotation = 20
shineGradient.Offset = Vector2.new(-1, 0)
shineGradient.Parent = shine

local barText = label(track, {
	Position = UDim2.new(0, 14, 0.14, 0),
	Size = UDim2.new(1, -28, 0.72, 0),
	Text = "0 / 50 GLOW",
	TextColor3 = WHITE,
	TextStrokeColor3 = NAVY,
	TextStrokeTransparency = 0,
	ZIndex = 3,
})

local streakChip = label(bar, {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, -10, 0, 7),
	Size = UDim2.fromOffset(80, 22),
	BackgroundTransparency = 0,
	BackgroundColor3 = GOLD,
	Text = "DAY 1",
	TextColor3 = NAVY,
	Visible = false,
	ZIndex = 3,
})
corner(streakChip, 11)
stroke(streakChip, WHITE, 2)

-- Quest tracker (top right, under the city buttons). The header folds it.
local TRACKER_W = 220
local tracker = Instance.new("Frame")
tracker.Name = "QuestTracker"
tracker.AnchorPoint = Vector2.new(1, 0)
tracker.Position = UDim2.new(1, -14, 0, 74)
tracker.Size = UDim2.fromOffset(TRACKER_W, 0)
tracker.AutomaticSize = Enum.AutomaticSize.Y
tracker.BackgroundColor3 = ROYAL_DARK
tracker.BackgroundTransparency = 0.12
tracker.Visible = false
tracker.Parent = gui
corner(tracker, 18)
stroke(tracker, WHITE, 3)
gradient(tracker, WHITE, Color3.fromRGB(170, 185, 225))
local trackerList = Instance.new("UIListLayout")
trackerList.SortOrder = Enum.SortOrder.LayoutOrder
trackerList.Parent = tracker

local trackerHeader = Instance.new("TextButton")
trackerHeader.Name = "Header"
trackerHeader.LayoutOrder = 1
trackerHeader.Size = UDim2.new(1, 0, 0, BUTTON_H)
trackerHeader.BackgroundTransparency = 1
trackerHeader.Text = ""
trackerHeader.AutoButtonColor = false
trackerHeader.Parent = tracker
local trackerTitle = label(trackerHeader, {
	Position = UDim2.fromOffset(16, 16),
	Size = UDim2.new(1, -70, 0, 28),
	Text = "QUESTS",
	TextColor3 = GOLD,
	TextStrokeColor3 = NAVY,
	TextStrokeTransparency = 0.4,
	TextXAlignment = Enum.TextXAlignment.Left,
})
local trackerFold = label(trackerHeader, {
	AnchorPoint = Vector2.new(1, 0.5),
	Position = UDim2.new(1, -12, 0.5, 0),
	Size = UDim2.fromOffset(36, 36),
	BackgroundTransparency = 0,
	BackgroundColor3 = WHITE,
	Text = "-",
	TextColor3 = ROYAL_DARK,
})
corner(trackerFold, 18)
juice(trackerHeader)

local trackerBody = Instance.new("Frame")
trackerBody.Name = "Body"
trackerBody.LayoutOrder = 2
trackerBody.Size = UDim2.fromScale(1, 0)
trackerBody.AutomaticSize = Enum.AutomaticSize.Y
trackerBody.BackgroundTransparency = 1
trackerBody.Parent = tracker
local bodyPad = Instance.new("UIPadding")
bodyPad.PaddingBottom = UDim.new(0, 12)
bodyPad.PaddingLeft = UDim.new(0, 16)
bodyPad.PaddingRight = UDim.new(0, 12)
bodyPad.Parent = trackerBody
local bodyList = Instance.new("UIListLayout")
bodyList.Padding = UDim.new(0, 4)
bodyList.SortOrder = Enum.SortOrder.LayoutOrder
bodyList.Parent = trackerBody

local trackerFolded = false
trackerHeader.Activated:Connect(function()
	trackerFolded = not trackerFolded
	trackerBody.Visible = not trackerFolded
	trackerFold.Text = if trackerFolded then "+" else "-"
end)

local function clearTracker()
	for _, child in trackerBody:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

local function trackerLine(order: number, text: string, color: Color3, height: number)
	label(trackerBody, {
		LayoutOrder = order,
		Size = UDim2.new(1, 0, 0, height),
		Text = text,
		TextColor3 = color,
		TextStrokeColor3 = NAVY,
		TextStrokeTransparency = 0.6,
		TextXAlignment = Enum.TextXAlignment.Left,
		TextWrapped = true,
	})
end

local function refreshTracker()
	clearTracker()
	local order = 0
	local function nextOrder(): number
		order += 1
		return order
	end
	local shown, hidden = 0, 0
	local maxShown = if compact then 1 else 3
	for _, quest in Quests.list do
		local q = state.quests[quest.id]
		if q and q.unlocked and not q.done and q.step >= 1 then
			if shown >= maxShown then
				hidden += 1
				continue
			end
			shown += 1
			local found = math.min(q.step - 1, quest.count)
			trackerLine(nextOrder(), quest.title, WHITE, 20)
			if found >= quest.count then
				trackerLine(nextOrder(), "Go back to " .. quest.npcName .. "!", Color3.fromRGB(140, 240, 160), 18)
			elseif quest.visit then
				trackerLine(nextOrder(), "Go to the gold ring by the giant screen", GOLD_LIGHT, 18)
			else
				trackerLine(
					nextOrder(),
					string.format("Find %s: %d / %d", quest.itemName, found, quest.count),
					GOLD_LIGHT,
					18
				)
			end
		end
	end
	if hidden > 0 then
		trackerLine(nextOrder(), string.format("+%d more", hidden), SKY, 16)
	end
	if shown == 0 then
		trackerLine(nextOrder(), "Talk to a hero with a gold ! over their head.", GOLD_LIGHT, 34)
	end
	local foundSecrets = 0
	for _, id in QuestSpots.SECRET_ORDER do
		if state.found[id] then
			foundSecrets += 1
		end
	end
	trackerLine(nextOrder(), string.format("Secrets found: %d / %d", foundSecrets, #QuestSpots.SECRET_ORDER), SKY, 16)
	trackerTitle.Text = if shown + hidden > 0 then string.format("QUESTS (%d)", shown + hidden) else "QUESTS"
	tracker.Visible = state.ready
end
onScaleChanged = function()
	if state.ready then
		refreshTracker()
	end
end

-- Little gold sparks that fly off the tip of the bar when Glow goes up.
local function sparkleAt(x: number, y: number)
	for i = 1, 10 do
		local spark = Instance.new("Frame")
		spark.AnchorPoint = Vector2.new(0.5, 0.5)
		spark.Position = UDim2.fromOffset(x, y)
		spark.Size = UDim2.fromOffset(10, 10)
		spark.Rotation = 45
		spark.BackgroundColor3 = if i % 3 == 0 then WHITE else GOLD_LIGHT
		spark.BorderSizePixel = 0
		spark.ZIndex = 6
		spark.Parent = bar
		local angle = (i / 10) * math.pi * 2 + math.random() * 0.4
		local distance = 26 + math.random() * 22
		tween(spark, 0.55 + math.random() * 0.2, {
			Position = UDim2.fromOffset(x + math.cos(angle) * distance, y + math.sin(angle) * distance - 10),
			Size = UDim2.fromOffset(2, 2),
			BackgroundTransparency = 1,
			Rotation = 225,
		})
		Debris:AddItem(spark, 0.9)
	end
end

local shownGlow = 0
local function refreshBar(animate: boolean)
	local glow = state.glow
	local level, floorNeed, nextNeed = Glow.progress(glow)
	levelNumber.Text = tostring(level)
	levelName.Text = string.upper(Glow.info(level).name)
	local ratio
	if nextNeed then
		ratio = (glow - floorNeed) / (nextNeed - floorNeed)
		barText.Text = string.format("%d / %d GLOW", glow, nextNeed)
	else
		ratio = 1
		barText.Text = string.format("FULLY CHEERED! %d GLOW", glow)
	end
	ratio = math.clamp(ratio, 0, 1)
	local target = UDim2.fromScale(ratio, 1)
	if animate then
		tween(fill, 0.7, { Size = target }, Enum.EasingStyle.Quint)
	else
		fill.Size = target
	end
	if glow > shownGlow and animate then
		-- Bounce the badge, sweep a shine and throw sparks off the tip.
		badgeScale.Scale = 1.18
		tween(badgeScale, 0.35, { Scale = 1 }, Enum.EasingStyle.Back)
		shineGradient.Offset = Vector2.new(-1, 0)
		tween(shineGradient, 0.7, { Offset = Vector2.new(1, 0) }, Enum.EasingStyle.Sine)
		local trackWidth = BAR_W - TRACK_X - 10
		sparkleAt(TRACK_X + math.max(ratio * trackWidth, 12), TRACK_Y + TRACK_H / 2)
	end
	shownGlow = glow
	streakChip.Visible = state.daily.streak > 0
	streakChip.Text = "DAY " .. tostring(state.daily.streak)
	bar.Visible = state.ready
end

-- Screen confetti (Frames, simulated every frame for a smooth fall).
local CONFETTI_COLORS = { GOLD, GOLD_LIGHT, ROYAL, WHITE, Color3.fromRGB(120, 180, 255), Color3.fromRGB(255, 150, 60) }
type Bit = { frame: Frame, x: number, y: number, vx: number, vy: number, spin: number, age: number, life: number }
local bits: { Bit } = {}

local function confetti(count: number, origin: Vector2)
	for _ = 1, count do
		local frame = Instance.new("Frame")
		frame.AnchorPoint = Vector2.new(0.5, 0.5)
		frame.BorderSizePixel = 0
		frame.BackgroundColor3 = CONFETTI_COLORS[math.random(1, #CONFETTI_COLORS)]
		frame.Size = UDim2.fromOffset(math.random(8, 12), math.random(14, 22))
		frame.Rotation = math.random(0, 360)
		frame.ZIndex = 40
		frame.Parent = gui
		corner(frame, 3)
		local angle = math.random() * math.pi * 2
		local speed = 240 + math.random() * 380
		table.insert(bits, {
			frame = frame,
			x = origin.X,
			y = origin.Y,
			vx = math.cos(angle) * speed,
			vy = math.sin(angle) * speed - 340,
			spin = (math.random() - 0.5) * 720,
			age = 0,
			life = 2 + math.random(),
		})
	end
end

RunService.RenderStepped:Connect(function(dt)
	for i = #bits, 1, -1 do
		local b = bits[i]
		b.age += dt
		b.vy = math.min(b.vy + 700 * dt, 420)
		b.vx *= 1 - math.min(dt * 1.5, 0.5)
		b.x += (b.vx + math.sin(b.age * 6 + i) * 40) * dt
		b.y += b.vy * dt
		b.frame.Position = UDim2.fromOffset(b.x, b.y)
		b.frame.Rotation += b.spin * dt
		if b.age > b.life - 0.4 then
			b.frame.BackgroundTransparency = math.clamp((b.age - (b.life - 0.4)) / 0.4, 0, 1)
		end
		if b.age >= b.life or b.y > canvas.Y + 40 then
			b.frame:Destroy()
			table.remove(bits, i)
		end
	end
end)

-- Quest cards (one at a time, queued). Slide down from the top.
local CARD_W, CARD_H = 400, 196
local CARD_SHOWN = UDim2.new(0.5, 0, 0, 12)
local CARD_HIDDEN = UDim2.new(0.5, 0, 0, -CARD_H - 40)

local card = Instance.new("Frame")
card.Name = "QuestCard"
card.AnchorPoint = Vector2.new(0.5, 0)
card.Position = CARD_HIDDEN
card.Size = UDim2.fromOffset(CARD_W, CARD_H)
card.BackgroundColor3 = WHITE
card.Visible = false
card.ZIndex = 10
card.Parent = gui
corner(card, 22)
stroke(card, ROYAL_DARK, 4)
gradient(card, WHITE, SKY)

local cardNpc = label(card, {
	Position = UDim2.fromOffset(18, -14),
	Size = UDim2.fromOffset(150, 30),
	BackgroundTransparency = 0,
	BackgroundColor3 = ROYAL,
	Text = "",
	TextColor3 = WHITE,
	ZIndex = 12,
})
corner(cardNpc, 15)
stroke(cardNpc, WHITE, 3)
local npcPad = Instance.new("UIPadding")
npcPad.PaddingTop = UDim.new(0, 5)
npcPad.PaddingBottom = UDim.new(0, 5)
npcPad.Parent = cardNpc

local cardTitle = label(card, {
	Position = UDim2.fromOffset(20, 22),
	Size = UDim2.new(1, -40, 0, 34),
	Text = "",
	TextColor3 = NAVY,
	TextXAlignment = Enum.TextXAlignment.Left,
	ZIndex = 11,
})
local cardText = label(card, {
	Position = UDim2.fromOffset(20, 60),
	Size = UDim2.new(1, -40, 0, 50),
	Text = "",
	TextColor3 = MUTED,
	TextWrapped = true,
	TextXAlignment = Enum.TextXAlignment.Left,
	TextYAlignment = Enum.TextYAlignment.Top,
	ZIndex = 11,
})
local cardReward = label(card, {
	AnchorPoint = Vector2.new(0, 0.5),
	Position = UDim2.new(0, 20, 1, -44),
	Size = UDim2.fromOffset(150, 40),
	BackgroundTransparency = 0,
	BackgroundColor3 = GOLD,
	Text = "+30 GLOW",
	TextColor3 = NAVY,
	ZIndex = 11,
})
corner(cardReward, 20)
stroke(cardReward, WHITE, 3)
gradient(cardReward, WHITE, Color3.fromRGB(255, 200, 140))
local rewardPad = Instance.new("UIPadding")
rewardPad.PaddingTop = UDim.new(0, 6)
rewardPad.PaddingBottom = UDim.new(0, 6)
rewardPad.Parent = cardReward

local cardOk = Instance.new("TextButton")
cardOk.AnchorPoint = Vector2.new(0.5, 0.5)
cardOk.Position = UDim2.new(1, -82, 1, -44)
cardOk.Size = UDim2.fromOffset(130, BUTTON_H)
cardOk.BackgroundColor3 = GOLD
cardOk.AutoButtonColor = false
cardOk.Font = FONT
cardOk.TextScaled = true
cardOk.TextColor3 = NAVY
cardOk.Text = "OK!"
cardOk.ZIndex = 11
cardOk.Parent = card
corner(cardOk, 16)
stroke(cardOk, WHITE, 3)
gradient(cardOk, WHITE, Color3.fromRGB(205, 205, 215))
local okPad = Instance.new("UIPadding")
okPad.PaddingTop = UDim.new(0.2, 0)
okPad.PaddingBottom = UDim.new(0.2, 0)
okPad.Parent = cardOk
juice(cardOk)

type Card = {
	npc: string?,
	title: string,
	text: string,
	reward: number?,
	rewardText: string?,
	celebrate: boolean?,
}
local cardQueue: { Card } = {}
local cardShowing = false
local cardToken = 0

local function hideCard()
	cardToken += 1
	local out = tween(card, 0.25, { Position = CARD_HIDDEN }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	out.Completed:Wait()
	card.Visible = false
	cardShowing = false
end

local showNextCard: () -> ()
showNextCard = function()
	if cardShowing or #cardQueue == 0 then
		return
	end
	local info = table.remove(cardQueue, 1) :: Card
	cardShowing = true
	cardToken += 1
	local myToken = cardToken
	cardNpc.Text = string.upper(info.npc or "")
	cardNpc.Visible = cardNpc.Text ~= ""
	cardTitle.Text = info.title
	cardText.Text = info.text
	if info.rewardText then
		cardReward.Text = info.rewardText
		cardReward.Visible = true
	elseif info.reward then
		cardReward.Text = string.format("+%d GLOW", info.reward)
		cardReward.Visible = true
	else
		cardReward.Visible = false
	end
	card.Visible = true
	card.Position = CARD_HIDDEN
	tween(card, 0.45, { Position = CARD_SHOWN }, Enum.EasingStyle.Back)
	if info.celebrate then
		task.delay(0.3, function()
			confetti(45, Vector2.new(canvas.X / 2, 12 + CARD_H / 2))
		end)
	end
	task.delay(7, function()
		if cardToken == myToken and cardShowing then
			hideCard()
			showNextCard()
		end
	end)
end

local function queueCard(info: Card)
	table.insert(cardQueue, info)
	showNextCard()
end

cardOk.Activated:Connect(function()
	if cardShowing then
		task.spawn(function()
			hideCard()
			showNextCard()
		end)
	end
end)

-- "+N GLOW" pops just above the bar.
local function popAboveBar(text: string)
	task.spawn(function()
		local pop = label(gui, {
			AnchorPoint = Vector2.new(0.5, 1),
			Position = UDim2.new(0.5, 30, 1, -BAR_H - 18),
			Size = UDim2.fromOffset(220, 34),
			Text = text,
			TextColor3 = GOLD,
			TextStrokeColor3 = NAVY,
			TextStrokeTransparency = 0,
			ZIndex = 8,
		})
		local popScale = Instance.new("UIScale")
		popScale.Scale = 0.4
		popScale.Parent = pop
		tween(popScale, 0.25, { Scale = 1 }, Enum.EasingStyle.Back)
		tween(pop, 1.1, { Position = UDim2.new(0.5, 30, 1, -BAR_H - 64) }, Enum.EasingStyle.Quad)
		task.wait(0.6)
		tween(pop, 0.45, { TextTransparency = 1, TextStrokeTransparency = 1 })
		Debris:AddItem(pop, 0.6)
	end)
end

local lastCappedNote = -math.huge
local function cappedNote()
	if os.clock() - lastCappedNote < 60 then
		return
	end
	lastCappedNote = os.clock()
	popAboveBar("Your pet is super glowy!")
	queueCard({
		npc = "Blokko",
		title = "Wow, so much Glow!",
		text = "Stars will give Glow again in a little while. Try a quest or find a secret!",
	})
end

local function levelUpBanner(level: number, name: string)
	local holder = Instance.new("Frame")
	holder.Name = "LevelUp"
	holder.AnchorPoint = Vector2.new(0.5, 0.5)
	holder.Position = UDim2.fromScale(0.5, 0.4)
	holder.Size = UDim2.fromOffset(440, 150)
	holder.BackgroundColor3 = GOLD
	holder.ZIndex = 30
	holder.Parent = gui
	corner(holder, 28)
	stroke(holder, WHITE, 5)
	gradient(holder, GOLD_LIGHT, Color3.fromRGB(255, 170, 30))
	local scale = Instance.new("UIScale")
	scale.Scale = 0.2
	scale.Parent = holder

	local ribbon = label(holder, {
		AnchorPoint = Vector2.new(0.5, 0),
		Position = UDim2.new(0.5, 0, 0, -26),
		Size = UDim2.fromOffset(220, 44),
		BackgroundTransparency = 0,
		BackgroundColor3 = ROYAL,
		Text = "LEVEL UP!",
		TextColor3 = WHITE,
		TextStrokeColor3 = NAVY,
		TextStrokeTransparency = 0.4,
		ZIndex = 32,
	})
	corner(ribbon, 22)
	stroke(ribbon, WHITE, 4)
	local ribbonPad = Instance.new("UIPadding")
	ribbonPad.PaddingTop = UDim.new(0, 6)
	ribbonPad.PaddingBottom = UDim.new(0, 6)
	ribbonPad.Parent = ribbon
	label(holder, {
		Position = UDim2.fromOffset(20, 28),
		Size = UDim2.new(1, -40, 0, 64),
		Text = string.format("LEVEL %d", level),
		TextColor3 = WHITE,
		TextStrokeColor3 = NAVY,
		TextStrokeTransparency = 0,
		ZIndex = 31,
	})
	label(holder, {
		Position = UDim2.fromOffset(20, 94),
		Size = UDim2.new(1, -40, 0, 38),
		Text = string.upper(name),
		TextColor3 = NAVY,
		ZIndex = 31,
	})

	tween(scale, 0.55, { Scale = 1 }, Enum.EasingStyle.Back)
	task.delay(2.6, function()
		local out = tween(scale, 0.3, { Scale = 0 }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
		out.Completed:Wait()
		holder:Destroy()
	end)
	-- A ring of gold sparks, then confetti.
	for i = 1, 24 do
		local spark = Instance.new("Frame")
		spark.AnchorPoint = Vector2.new(0.5, 0.5)
		spark.Position = UDim2.fromScale(0.5, 0.4)
		spark.Size = UDim2.fromOffset(14, 14)
		spark.Rotation = 45
		spark.BackgroundColor3 = if i % 2 == 0 then GOLD else WHITE
		spark.BorderSizePixel = 0
		spark.ZIndex = 29
		spark.Parent = gui
		local angle = (i / 24) * math.pi * 2
		tween(spark, 0.9, {
			Position = UDim2.new(0.5, math.cos(angle) * 300, 0.4, math.sin(angle) * 180),
			BackgroundTransparency = 1,
			Rotation = 225,
		}, Enum.EasingStyle.Quad)
		Debris:AddItem(spark, 1)
	end
	confetti(70, Vector2.new(canvas.X / 2, canvas.Y * 0.4))
	playPing(1.0, 0.6)
	task.delay(0.15, playPing, 1.25, 0.6)
	task.delay(0.3, playPing, 1.5, 0.6)
end

updateScale()
local function watchCamera()
	local camera = workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(updateScale)
	end
	updateScale()
end
watchCamera()
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(watchCamera)

---------------------------------------------------------------------------
-- NPC "!" markers
---------------------------------------------------------------------------

-- BillboardGuis can't render inside a ScreenGui, so they go straight into PlayerGui.
local playerGui = player:WaitForChild("PlayerGui")

local npcMarkers: { [string]: BillboardGui } = {}

-- "new" = gold "!" (something to start), "ready" = green "!" (hand it in).
local function npcMarkerKind(npcId: string): string?
	if not state.ready then
		return nil
	end
	if npcId == Quests.DAILY_NPC and state.daily.ready then
		return "new"
	end
	local kind = nil
	for _, quest in Quests.forNpc(npcId) do
		local q = state.quests[quest.id]
		if q and q.unlocked and not q.done then
			if q.step >= quest.count + 1 then
				return "ready"
			elseif q.step == 0 then
				kind = kind or "new"
			end
		end
	end
	return kind
end

local function refreshNpcMarkers()
	local folder = workspace:FindFirstChild("HeroNPCs")
	if not folder then
		return
	end
	for _, model in folder:GetChildren() do
		local npcId = model:GetAttribute("NpcId")
		local head = model:FindFirstChild("Head")
		if type(npcId) == "string" and head and head:IsA("BasePart") then
			local marker = npcMarkers[npcId]
			if not marker then
				marker = Instance.new("BillboardGui")
				marker.Name = "HeroHQ_NpcMarker_" .. npcId
				marker.ResetOnSpawn = false
				marker.Adornee = head
				marker.Size = UDim2.fromOffset(46, 46)
				marker.StudsOffset = Vector3.new(0, 6, 0)
				marker.AlwaysOnTop = true
				marker.LightInfluence = 0
				marker.MaxDistance = 400
				marker.Parent = playerGui
				local bubble = label(marker, {
					Name = "Bubble",
					Size = UDim2.fromScale(1, 1),
					BackgroundTransparency = 0,
					BackgroundColor3 = GOLD,
					Text = "!",
					TextColor3 = DARK,
				})
				corner(bubble, 23)
				stroke(bubble, DARK, 3)
				npcMarkers[npcId] = marker
			end
			local kind = npcMarkerKind(npcId)
			marker.Enabled = kind ~= nil
			local bubble = marker:FindFirstChild("Bubble") :: TextLabel?
			if bubble then
				bubble.BackgroundColor3 = if kind == "ready" then GREEN else GOLD
			end
		end
	end
end

---------------------------------------------------------------------------
-- Applying server state and events
---------------------------------------------------------------------------

local function applyState(newState: any)
	if type(newState) ~= "table" or not newState.ready then
		return
	end
	local firstTime = not state.ready
	state.ready = true
	state.glow = if type(newState.glow) == "number" then newState.glow else 0
	state.quests = if type(newState.quests) == "table" then newState.quests else {}
	state.found = if type(newState.found) == "table" then newState.found else {}
	if type(newState.daily) == "table" then
		state.daily = {
			streak = tonumber(newState.daily.streak) or 0,
			ready = newState.daily.ready == true,
		}
	end
	if type(newState.starWaits) == "table" then
		local now = os.clock()
		for idText, wait in newState.starWaits do
			local id = tonumber(idText)
			if id and type(wait) == "number" then
				starReadyAt[id] = now + wait
			end
		end
	end
	refreshBar(not firstTime)
	refreshTracker()
	refreshQuestItems()
	refreshSecrets()
	refreshNpcMarkers()
end

local lastStarPosition: Vector3? = nil

glowEvent.OnClientEvent:Connect(function(name: any, payload: any)
	if name == "state" then
		applyState(payload)
	elseif name == "star" and type(payload) == "table" then
		local id = tonumber(payload.id)
		if id then
			starReadyAt[id] = os.clock() + (tonumber(payload.wait) or Glow.STAR_RESPAWN_SECONDS)
			starPendingUntil[id] = nil
			lastStarPosition = QuestSpots.stars[id]
		end
	elseif name == "starSync" and type(payload) == "table" then
		local id = tonumber(payload.id)
		if id then
			starReadyAt[id] = os.clock() + (tonumber(payload.wait) or 0)
			starPendingUntil[id] = nil
		end
	elseif name == "gain" and type(payload) == "table" then
		local amount = tonumber(payload.amount) or 0
		state.glow += amount -- the next "state" push corrects it if needed
		refreshBar(true)
		popAboveBar(string.format("+%d GLOW", amount))
		if payload.reason == "Cheer Star" and lastStarPosition then
			burst(lastStarPosition, GOLD, "+" .. amount, true)
			lastStarPosition = nil
		end
	elseif name == "levelUp" and type(payload) == "table" then
		levelUpBanner(tonumber(payload.level) or 1, tostring(payload.name or ""))
	elseif name == "capped" then
		cappedNote()
	elseif name == "card" and type(payload) == "table" then
		queueCard({
			npc = tostring(payload.npc or ""),
			title = tostring(payload.title or ""),
			text = tostring(payload.text or ""),
			reward = tonumber(payload.reward),
			celebrate = payload.finished == true,
		})
		if payload.finished then
			playPing(1.2, 0.6)
		end
	elseif name == "item" and type(payload) == "table" then
		local key = tostring(payload.key)
		itemPendingUntil[key] = nil
		for _, item in activeItems do
			if item.key == key then
				burst(item.spinner.base, GOLD)
			end
		end
		playPing(1.1 + (tonumber(payload.found) or 0) * 0.08)
		if type(payload.text) == "string" then
			queueCard({ title = "All found!", text = payload.text })
		end
	elseif name == "itemSync" and type(payload) == "table" then
		itemPendingUntil[tostring(payload.key)] = nil
	elseif name == "secret" and type(payload) == "table" then
		local id = tostring(payload.id)
		secretPendingUntil[id] = nil
		local secret = QuestSpots.secrets[id]
		if secret then
			burst(secret.position, Color3.fromRGB(200, 200, 215))
		end
		playPing(0.8, 0.6)
		queueCard({
			npc = "Secret",
			title = "You found a secret!",
			text = tostring(payload.name or "Something hidden") .. ". Can you find them all?",
			reward = tonumber(payload.reward),
		})
	elseif name == "flicker" then
		flickerScreen()
	end
end)

task.spawn(function()
	local ok, initial = pcall(function()
		return getGlowState:InvokeServer()
	end)
	if ok then
		applyState(initial)
	end
end)

-- NPCs may be built a moment after we start.
task.spawn(function()
	local folder = workspace:WaitForChild("HeroNPCs", 30)
	if folder then
		refreshNpcMarkers()
		folder.ChildAdded:Connect(function()
			task.wait(0.5)
			refreshNpcMarkers()
		end)
	end
end)

---------------------------------------------------------------------------
-- Every frame: spin things; ten times a second: check what we touched.
---------------------------------------------------------------------------

local function spin(spinner: Spinner, t: number)
	local bob = math.sin(t * 2 + spinner.phase) * 0.35
	if spinner.spin then
		spinner.model:PivotTo(
			CFrame.new(spinner.base + Vector3.new(0, bob, 0)) * CFrame.Angles(0, t * 1.6 + spinner.phase, 0)
		)
	end
end

local checkTimer = 0
RunService.Heartbeat:Connect(function(dt)
	local now = os.clock()
	local root = getRoot()
	local rootPos = root and root.Position

	-- Show/hide stars and spin the ones that are near.
	for id, star in stars do
		local visible = state.ready and starVisible(id, now)
		local wantParent = if visible then worldFolder else nil
		if star.model.Parent ~= wantParent then
			star.model.Parent = wantParent
		end
		if visible and (not rootPos or (rootPos - star.base).Magnitude < ANIMATE_DISTANCE) then
			spin(star, now)
		end
	end
	for _, spinner in itemSpinners do
		spin(spinner, now)
	end

	checkTimer += dt
	if checkTimer < 0.1 or not rootPos or not state.ready then
		return
	end
	checkTimer = 0

	for id, star in stars do
		if starVisible(id, now) and (rootPos - star.base).Magnitude <= STAR_TOUCH then
			starPendingUntil[id] = now + PENDING_SECONDS
			burst(star.base, GOLD)
			playPing(1.5 + math.random() * 0.3, 0.35)
			glowRequest:FireServer("star", id)
		end
	end

	for _, item in activeItems do
		local key = item.key
		if now >= (itemPendingUntil[key] or 0) then
			local offset = rootPos - item.spinner.base
			local distance = if item.visit then Vector3.new(offset.X, 0, offset.Z).Magnitude else offset.Magnitude
			local reach = if item.visit then QuestSpots.VISIT_RADIUS * 0.6 else ITEM_TOUCH
			if distance <= reach then
				itemPendingUntil[key] = now + PENDING_SECONDS
				glowRequest:FireServer("item", key)
			end
		end
	end

	for id in secretModels do
		local secret = QuestSpots.secrets[id]
		if secret and now >= (secretPendingUntil[id] or 0) then
			if (rootPos - secret.position).Magnitude <= ITEM_TOUCH then
				secretPendingUntil[id] = now + PENDING_SECONDS
				glowRequest:FireServer("secret", id)
			end
		end
	end
end)
