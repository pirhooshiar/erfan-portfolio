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
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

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

-- Palette (matches the HUD).
local GOLD = Color3.fromRGB(255, 196, 46)
local GOLD_LIGHT = Color3.fromRGB(255, 232, 140)
local DARK = Color3.fromRGB(32, 34, 46)
local WHITE = Color3.fromRGB(255, 255, 255)
local GREEN = Color3.fromRGB(70, 200, 110)
local CREAM = Color3.fromRGB(250, 248, 240)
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
---------------------------------------------------------------------------

local function corner(parent: Instance, radius: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = parent
end

local function stroke(parent: Instance, color: Color3, thickness: number)
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Thickness = thickness
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = parent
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

local gui = Instance.new("ScreenGui")
gui.Name = "HeroHQ_Glow"
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.DisplayOrder = 2
gui.Parent = player:WaitForChild("PlayerGui")

local uiScale = Instance.new("UIScale")
uiScale.Parent = gui
local function updateScale()
	local camera = workspace.CurrentCamera
	if camera then
		uiScale.Scale = math.clamp(camera.ViewportSize.Y / 760, 0.62, 1.15)
	end
end
updateScale()
if workspace.CurrentCamera then
	workspace.CurrentCamera:GetPropertyChangedSignal("ViewportSize"):Connect(updateScale)
end

-- Glow bar (bottom centre, clear of the phone thumbstick and jump button).
local bar = Instance.new("Frame")
bar.Name = "GlowBar"
bar.AnchorPoint = Vector2.new(0.5, 1)
bar.Position = UDim2.new(0.5, 0, 1, -16)
bar.Size = UDim2.fromOffset(360, 62)
bar.BackgroundTransparency = 1
bar.Visible = false
bar.Parent = gui

local badge = Instance.new("Frame")
badge.Name = "Level"
badge.Size = UDim2.fromOffset(62, 62)
badge.BackgroundColor3 = GOLD
badge.ZIndex = 3
badge.Parent = bar
corner(badge, 31)
stroke(badge, DARK, 4)
label(badge, {
	Position = UDim2.fromScale(0, 0.12),
	Size = UDim2.fromScale(1, 0.28),
	Text = "LV",
	TextColor3 = DARK,
	ZIndex = 4,
})
local levelNumber = label(badge, {
	Position = UDim2.fromScale(0, 0.36),
	Size = UDim2.fromScale(1, 0.5),
	Text = "1",
	TextColor3 = DARK,
	ZIndex = 4,
})

local levelName = label(bar, {
	Position = UDim2.new(0, 70, 0, 0),
	Size = UDim2.new(1, -150, 0, 22),
	Text = "PET GLOW",
	TextColor3 = WHITE,
	TextStrokeColor3 = DARK,
	TextStrokeTransparency = 0,
	TextXAlignment = Enum.TextXAlignment.Left,
})

local track = Instance.new("Frame")
track.Name = "Track"
track.Position = UDim2.new(0, 52, 0, 26)
track.Size = UDim2.new(1, -52, 0, 30)
track.BackgroundColor3 = DARK
track.ClipsDescendants = true
track.Parent = bar
corner(track, 15)
stroke(track, DARK, 3)

local fill = Instance.new("Frame")
fill.Name = "Fill"
fill.Size = UDim2.fromScale(0, 1)
fill.BackgroundColor3 = WHITE
fill.BorderSizePixel = 0
fill.Parent = track
corner(fill, 15)
local fillGradient = Instance.new("UIGradient")
fillGradient.Color = ColorSequence.new(GOLD, GOLD_LIGHT)
fillGradient.Parent = fill

local barText = label(track, {
	Position = UDim2.new(0, 18, 0.12, 0),
	Size = UDim2.new(1, -24, 0.76, 0),
	Text = "0 / 50 GLOW",
	TextColor3 = WHITE,
	TextStrokeColor3 = DARK,
	TextStrokeTransparency = 0,
	ZIndex = 2,
})

local streakChip = label(bar, {
	AnchorPoint = Vector2.new(1, 0),
	Position = UDim2.new(1, 0, 0, 0),
	Size = UDim2.fromOffset(78, 22),
	BackgroundTransparency = 0,
	BackgroundColor3 = Color3.fromRGB(255, 120, 90),
	Text = "DAY 1",
	TextColor3 = WHITE,
	Visible = false,
})
corner(streakChip, 11)

-- Quest tracker (right side).
local tracker = Instance.new("Frame")
tracker.Name = "QuestTracker"
tracker.AnchorPoint = Vector2.new(1, 0)
tracker.Position = UDim2.new(1, -14, 0.3, 0)
tracker.Size = UDim2.fromOffset(250, 0)
tracker.AutomaticSize = Enum.AutomaticSize.Y
tracker.BackgroundColor3 = DARK
tracker.BackgroundTransparency = 0.25
tracker.Visible = false
tracker.Parent = gui
corner(tracker, 14)
local trackerPad = Instance.new("UIPadding")
trackerPad.PaddingTop = UDim.new(0, 10)
trackerPad.PaddingBottom = UDim.new(0, 10)
trackerPad.PaddingLeft = UDim.new(0, 12)
trackerPad.PaddingRight = UDim.new(0, 12)
trackerPad.Parent = tracker
local trackerList = Instance.new("UIListLayout")
trackerList.Padding = UDim.new(0, 6)
trackerList.SortOrder = Enum.SortOrder.LayoutOrder
trackerList.Parent = tracker

local function clearTracker()
	for _, child in tracker:GetChildren() do
		if child:IsA("GuiObject") then
			child:Destroy()
		end
	end
end

local function trackerLine(order: number, text: string, color: Color3, height: number)
	label(tracker, {
		LayoutOrder = order,
		Size = UDim2.new(1, 0, 0, height),
		Text = text,
		TextColor3 = color,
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
	trackerLine(nextOrder(), "QUESTS", GOLD, 22)
	local any = false
	for _, quest in Quests.list do
		local q = state.quests[quest.id]
		if q and q.unlocked and not q.done and q.step >= 1 then
			any = true
			local found = math.min(q.step - 1, quest.count)
			trackerLine(nextOrder(), quest.title, WHITE, 20)
			if found >= quest.count then
				trackerLine(nextOrder(), "Go back to " .. quest.npcName .. "!", GREEN, 18)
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
	if not any then
		trackerLine(nextOrder(), "Talk to a hero with a gold ! over their head.", GOLD_LIGHT, 34)
	end
	local foundSecrets = 0
	for _, id in QuestSpots.SECRET_ORDER do
		if state.found[id] then
			foundSecrets += 1
		end
	end
	trackerLine(
		nextOrder(),
		string.format("Secrets found: %d / %d", foundSecrets, #QuestSpots.SECRET_ORDER),
		Color3.fromRGB(200, 200, 215),
		16
	)
	tracker.Visible = state.ready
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
	local target = UDim2.fromScale(math.clamp(ratio, 0, 1), 1)
	if animate then
		TweenService:Create(fill, TweenInfo.new(0.35, Enum.EasingStyle.Quad), { Size = target }):Play()
	else
		fill.Size = target
	end
	if glow > shownGlow and animate then
		-- A little bounce on the badge whenever Glow goes up.
		badge.Size = UDim2.fromOffset(70, 70)
		badge.Position = UDim2.fromOffset(-4, -4)
		TweenService:Create(badge, TweenInfo.new(0.3, Enum.EasingStyle.Back), {
			Size = UDim2.fromOffset(62, 62),
			Position = UDim2.fromOffset(0, 0),
		}):Play()
	end
	shownGlow = glow
	streakChip.Visible = state.daily.streak > 0
	streakChip.Text = "DAY " .. tostring(state.daily.streak)
	bar.Visible = state.ready
end

-- Quest cards (one at a time, queued).
local card = Instance.new("Frame")
card.Name = "QuestCard"
card.AnchorPoint = Vector2.new(0.5, 0)
card.Position = UDim2.new(0.5, 0, 0, -200)
card.Size = UDim2.fromOffset(440, 170)
card.BackgroundColor3 = CREAM
card.Visible = false
card.Parent = gui
corner(card, 18)
stroke(card, DARK, 4)
local cardNpc = label(card, {
	Position = UDim2.new(0, 18, 0, 10),
	Size = UDim2.new(0.5, 0, 0, 22),
	Text = "",
	TextColor3 = Color3.fromRGB(45, 110, 220),
	TextXAlignment = Enum.TextXAlignment.Left,
})
local cardTitle = label(card, {
	Position = UDim2.new(0, 18, 0, 32),
	Size = UDim2.new(1, -36, 0, 34),
	Text = "",
	TextColor3 = DARK,
	TextXAlignment = Enum.TextXAlignment.Left,
})
local cardText = label(card, {
	Position = UDim2.new(0, 18, 0, 70),
	Size = UDim2.new(1, -36, 0, 50),
	Text = "",
	TextColor3 = MUTED,
	TextWrapped = true,
	TextXAlignment = Enum.TextXAlignment.Left,
	TextYAlignment = Enum.TextYAlignment.Top,
})
local cardReward = label(card, {
	Position = UDim2.new(0, 18, 1, -42),
	Size = UDim2.fromOffset(150, 30),
	BackgroundTransparency = 0,
	BackgroundColor3 = GOLD,
	Text = "+30 GLOW",
	TextColor3 = DARK,
})
corner(cardReward, 15)
local cardOk = Instance.new("TextButton")
cardOk.AnchorPoint = Vector2.new(1, 1)
cardOk.Position = UDim2.new(1, -14, 1, -12)
cardOk.Size = UDim2.fromOffset(96, 36)
cardOk.BackgroundColor3 = GREEN
cardOk.Font = FONT
cardOk.TextScaled = true
cardOk.TextColor3 = WHITE
cardOk.Text = "OK!"
cardOk.Parent = card
corner(cardOk, 12)
stroke(cardOk, DARK, 3)

type Card = { npc: string?, title: string, text: string, reward: number?, rewardText: string? }
local cardQueue: { Card } = {}
local cardShowing = false
local cardToken = 0

local function hideCard()
	cardToken += 1
	local out = TweenService:Create(card, TweenInfo.new(0.25), { Position = UDim2.new(0.5, 0, 0, -200) })
	out:Play()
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
	card.Position = UDim2.new(0.5, 0, 0, -200)
	TweenService:Create(card, TweenInfo.new(0.4, Enum.EasingStyle.Back), { Position = UDim2.new(0.5, 0, 0, 100) })
		:Play()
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
	local pop = label(gui, {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 30, 1, -84),
		Size = UDim2.fromOffset(200, 30),
		Text = text,
		TextColor3 = GOLD,
		TextStrokeColor3 = DARK,
		TextStrokeTransparency = 0,
	})
	TweenService:Create(pop, TweenInfo.new(0.9, Enum.EasingStyle.Quad), {
		Position = UDim2.new(0.5, 30, 1, -124),
		TextTransparency = 1,
		TextStrokeTransparency = 1,
	}):Play()
	Debris:AddItem(pop, 1)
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
	local banner = label(gui, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.4),
		Size = UDim2.fromOffset(520, 110),
		Text = string.format("LEVEL %d!\n%s", level, string.upper(name)),
		TextColor3 = GOLD,
		TextStrokeColor3 = DARK,
		TextStrokeTransparency = 0,
	})
	local scale = Instance.new("UIScale")
	scale.Scale = 0.2
	scale.Parent = banner
	TweenService:Create(scale, TweenInfo.new(0.5, Enum.EasingStyle.Back), { Scale = 1 }):Play()
	task.delay(2.4, function()
		TweenService:Create(banner, TweenInfo.new(0.5), { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
		Debris:AddItem(banner, 0.6)
	end)
	-- A ring of gold sparks on screen.
	for i = 1, 24 do
		local spark = Instance.new("Frame")
		spark.AnchorPoint = Vector2.new(0.5, 0.5)
		spark.Position = UDim2.fromScale(0.5, 0.4)
		spark.Size = UDim2.fromOffset(12, 12)
		spark.Rotation = 45
		spark.BackgroundColor3 = if i % 2 == 0 then GOLD else GOLD_LIGHT
		spark.BorderSizePixel = 0
		spark.Parent = gui
		local angle = (i / 24) * math.pi * 2
		TweenService:Create(spark, TweenInfo.new(0.9, Enum.EasingStyle.Quad), {
			Position = UDim2.new(0.5, math.cos(angle) * 260, 0.4, math.sin(angle) * 160),
			BackgroundTransparency = 1,
			Rotation = 225,
		}):Play()
		Debris:AddItem(spark, 1)
	end
	playPing(1.0, 0.6)
	task.delay(0.15, playPing, 1.25, 0.6)
	task.delay(0.3, playPing, 1.5, 0.6)
end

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
