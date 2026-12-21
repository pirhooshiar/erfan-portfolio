--[[
	Places (client)
	---------------
	Helps kids find their way around Brightville:

	  * PLACES button (top, just left of the DANCE / MUSIC / INVITE buttons)
	    opens a panel with a big card for every zone in Shared.Zones (in
	    `order`) and a mini map of the town. Tapping a card, or a zone on the
	    map, asks the server to take you there (ReplicatedStorage.Remotes.Travel,
	    see src/server/travel/TravelService.luau) behind a quick fade to white.
	    The map shows you (white dot with a nose that points where you face)
	    and your Roblox friends in this server (gold dots, no names).
	  * Zone banner: when you walk into a new area, a soft banner with its name
	    and blurb slides down at the top for about 3 seconds (never in the
	    first 2 seconds after spawning).

	Style matches the HUD (FredokaOne, royal / gold / white, rounded panels,
	one UIScale for the whole screen, touch targets >= 44 px). Closes with the
	X, by tapping outside, with Escape / gamepad B. M opens it on a keyboard.
	Hidden while filming (workspace attribute FilmScene, and CleanFrame turns
	the whole ScreenGui off). No images, no typed text, nothing personal.
]]

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Zones = require(Shared:WaitForChild("Zones"))

type Zone = {
	id: string,
	name: string,
	blurb: string,
	rect: { number },
	spot: Vector3,
	face: Vector3,
	color: Color3,
	order: number,
}

local player = Players.LocalPlayer

---------------------------------------------------------------------------
-- Brightville style (same palette as the HUD)
---------------------------------------------------------------------------

local ROYAL = Color3.fromRGB(45, 110, 220)
local ROYAL_DARK = Color3.fromRGB(24, 58, 150)
local NAVY = Color3.fromRGB(22, 32, 72)
local SKY = Color3.fromRGB(225, 236, 255)
local GOLD = Color3.fromRGB(255, 196, 46)
local WHITE = Color3.fromRGB(255, 255, 255)
local RED = Color3.fromRGB(232, 78, 78)
local MUTED = Color3.fromRGB(88, 100, 140)
local GRASS = Color3.fromRGB(150, 205, 120)
local FONT = Enum.Font.FredokaOne

local CHIME_SOUND = "rbxasset://sounds/electronicpingshort.wav" -- ships with the Roblox client

-- Town bounds for the mini map (studs). Up on the map is -Z (the way you face
-- at spawn), right is +X.
local MAP_MIN_X, MAP_MAX_X = -380, 380
local MAP_MIN_Z, MAP_MAX_Z = -440, 330

local COOLDOWN = 4 -- matches TravelService
local BANNER_SECONDS = 3
local SPAWN_QUIET = 2
local CHECK_EVERY = 0.5

-- The CityHUD buttons (DANCE / MUSIC / INVITE) are unscaled, 348 px wide and
-- 14 px from the right edge; the PLACES button sits just left of them.
local CITY_BAR_RIGHT_PX = 14 + 348 + 10
local BUTTON_TOP_PX = 8

local function filming(): boolean
	return workspace:GetAttribute("FilmScene") == true
end

---------------------------------------------------------------------------
-- UI helpers
---------------------------------------------------------------------------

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

local function corner(parent: Instance, radius: number?): UICorner
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius or 14)
	c.Parent = parent
	return c
end

local function round(parent: Instance)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0.5, 0)
	c.Parent = parent
end

local function stroke(parent: Instance, color: Color3, thickness: number?, transparency: number?): UIStroke
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Thickness = thickness or 3
	s.Transparency = transparency or 0
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.LineJoinMode = Enum.LineJoinMode.Round
	s.Parent = parent
	return s
end

local function gradient(parent: Instance, top: Color3, bottom: Color3): UIGradient
	local g = Instance.new("UIGradient")
	g.Color = ColorSequence.new(top, bottom)
	g.Rotation = 90
	g.Parent = parent
	return g
end

local function text(parent: Instance, props: { [string]: any }): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Font = FONT
	label.TextScaled = true
	label.TextColor3 = NAVY
	for key, value in props do
		(label :: any)[key] = value
	end
	label.Parent = parent
	return label
end

-- Outlined white text (for text over colour).
local function bold(parent: Instance, props: { [string]: any }): TextLabel
	local label = text(parent, props)
	if props.TextColor3 == nil then
		label.TextColor3 = WHITE
	end
	label.TextStrokeColor3 = NAVY
	label.TextStrokeTransparency = if props.TextStrokeTransparency ~= nil then props.TextStrokeTransparency else 0.35
	return label
end

-- Hover grows a little, press squishes, release pops back.
local function juice(b: GuiButton)
	local scale = Instance.new("UIScale")
	scale.Parent = b
	local hovering = false
	local function to(value: number, seconds: number?)
		tween(scale, seconds or 0.14, { Scale = value }, Enum.EasingStyle.Back)
	end
	b.MouseEnter:Connect(function()
		if UserInputService:GetLastInputType() ~= Enum.UserInputType.Touch then
			hovering = true
			to(1.04)
		end
	end)
	b.MouseLeave:Connect(function()
		hovering = false
		to(1)
	end)
	b.MouseButton1Down:Connect(function()
		tween(scale, 0.07, { Scale = 0.94 })
	end)
	b.MouseButton1Up:Connect(function()
		to(if hovering then 1.04 else 1, 0.2)
	end)
	b.Activated:Connect(function()
		if UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
			hovering = false
			to(1, 0.2)
		end
	end)
end

-- A map pin made of shapes: a round head with a hole and a pointed tip.
local function makePin(parent: Instance, size: number, color: Color3, holeColor: Color3, zIndex: number): Frame
	local pin = Instance.new("Frame")
	pin.Name = "Pin"
	pin.BackgroundTransparency = 1
	pin.Size = UDim2.fromOffset(size, size * 1.3)
	pin.ZIndex = zIndex
	pin.Parent = parent

	local tip = Instance.new("Frame")
	tip.Name = "Tip"
	tip.AnchorPoint = Vector2.new(0.5, 0.5)
	tip.Position = UDim2.new(0.5, 0, 0, size * 0.78)
	tip.Size = UDim2.fromOffset(size * 0.58, size * 0.58)
	tip.Rotation = 45
	tip.BackgroundColor3 = color
	tip.BorderSizePixel = 0
	tip.ZIndex = zIndex
	tip.Parent = pin
	corner(tip, math.max(2, size * 0.08))

	local head = Instance.new("Frame")
	head.Name = "Head"
	head.AnchorPoint = Vector2.new(0.5, 0)
	head.Position = UDim2.fromScale(0.5, 0)
	head.Size = UDim2.fromOffset(size, size)
	head.BackgroundColor3 = color
	head.BorderSizePixel = 0
	head.ZIndex = zIndex
	head.Parent = pin
	round(head)

	local hole = Instance.new("Frame")
	hole.Name = "Hole"
	hole.AnchorPoint = Vector2.new(0.5, 0.5)
	hole.Position = UDim2.fromScale(0.5, 0.5)
	hole.Size = UDim2.fromScale(0.42, 0.42)
	hole.BackgroundColor3 = holeColor
	hole.BorderSizePixel = 0
	hole.ZIndex = zIndex + 1
	hole.Parent = head
	round(hole)

	return pin
end

local function playChime()
	local sound = Instance.new("Sound")
	sound.SoundId = CHIME_SOUND
	sound.Volume = 0.4
	sound.PlaybackSpeed = 1.3
	sound.Parent = SoundService
	SoundService:PlayLocalSound(sound)
	task.delay(3, function()
		sound:Destroy()
	end)
end

---------------------------------------------------------------------------
-- Screen setup + mobile scale
---------------------------------------------------------------------------

local playerGui = player:WaitForChild("PlayerGui")

local gui = Instance.new("ScreenGui")
gui.Name = "HeroHQ_Places"
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.DisplayOrder = 6 -- above the HUD (4) and Hero Park toasts (5) so the panel is on top
gui.Parent = playerGui

local uiScale = Instance.new("UIScale")
uiScale.Parent = gui

-- Everything lives in `root`, so filming can hide it without touching
-- gui.Enabled (CleanFrame owns that while a scene runs).
local root = Instance.new("Frame")
root.Name = "Root"
root.Size = UDim2.fromScale(1, 1)
root.BackgroundTransparency = 1
root.Parent = gui

-- The white travel fade covers the whole screen, top bar included.
local fadeGui = Instance.new("ScreenGui")
fadeGui.Name = "HeroHQ_TravelFade"
fadeGui.ResetOnSpawn = false
fadeGui.IgnoreGuiInset = true
fadeGui.DisplayOrder = 40
fadeGui.Parent = playerGui

local fade = Instance.new("Frame")
fade.Name = "Fade"
fade.Size = UDim2.fromScale(1, 1)
fade.BackgroundColor3 = WHITE
fade.BackgroundTransparency = 1
fade.BorderSizePixel = 0
fade.Visible = false
fade.Parent = fadeGui

local canvas = Vector2.new(1000, 640)
local scaleNow = 1
local fitCallbacks: { () -> () } = {}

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
	scaleNow = math.clamp(math.min(size.Y / 640, size.X / 1000), 0.75, 1.25)
	uiScale.Scale = scaleNow
	canvas = size / scaleNow
	for _, callback in fitCallbacks do
		callback()
	end
end

local function fitToCanvas(frame: GuiObject, designSize: Vector2)
	local fit = Instance.new("UIScale")
	fit.Parent = frame
	table.insert(fitCallbacks, function()
		fit.Scale = math.min(1, (canvas.X * 0.95) / designSize.X, (canvas.Y * 0.95) / designSize.Y)
	end)
end

---------------------------------------------------------------------------
-- PLACES button
---------------------------------------------------------------------------

local BUTTON_W, BUTTON_H = 156, 60 -- x0.75 minimum scale = 45 px tall

local placesButton = Instance.new("TextButton")
placesButton.Name = "PlacesButton"
placesButton.AnchorPoint = Vector2.new(1, 0)
placesButton.Size = UDim2.fromOffset(BUTTON_W, BUTTON_H)
placesButton.AutoButtonColor = false
placesButton.Text = ""
placesButton.BackgroundColor3 = GOLD
placesButton.Visible = false -- shown once the Travel remote exists
placesButton.Parent = root
corner(placesButton, 16)
stroke(placesButton, WHITE, 3)
gradient(placesButton, WHITE, Color3.fromRGB(205, 205, 215))
juice(placesButton)

do
	local pin = makePin(placesButton, 26, RED, WHITE, 2)
	pin.AnchorPoint = Vector2.new(0, 0.5)
	pin.Position = UDim2.new(0, 14, 0.5, 0)
	text(placesButton, {
		Name = "Label",
		AnchorPoint = Vector2.new(0, 0.5),
		Position = UDim2.new(0, 48, 0.5, 0),
		Size = UDim2.new(1, -58, 0, 30),
		Text = "PLACES",
		TextColor3 = NAVY,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 2,
	})
end

local function placeButton()
	-- Offsets are in UI units; convert the CityHUD's pixel layout.
	placesButton.Position = UDim2.new(1, -CITY_BAR_RIGHT_PX / scaleNow, 0, BUTTON_TOP_PX / scaleNow)
end
table.insert(fitCallbacks, placeButton)

---------------------------------------------------------------------------
-- Small hint pill (cooldown / can't travel)
---------------------------------------------------------------------------

local hint = text(root, {
	Name = "Hint",
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 80),
	Size = UDim2.fromOffset(340, 44),
	BackgroundTransparency = 0.1,
	BackgroundColor3 = ROYAL_DARK,
	TextColor3 = WHITE,
	Visible = false,
	ZIndex = 30,
})
corner(hint, 22)
stroke(hint, WHITE, 3)
do
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 8)
	pad.PaddingBottom = UDim.new(0, 8)
	pad.PaddingLeft = UDim.new(0, 16)
	pad.PaddingRight = UDim.new(0, 16)
	pad.Parent = hint
end
local hintToken = 0

local function showHint(message: string)
	hintToken += 1
	local my = hintToken
	hint.Text = message
	hint.Visible = true
	task.delay(2.2, function()
		if hintToken == my then
			hint.Visible = false
		end
	end)
end

---------------------------------------------------------------------------
-- Zone banner (top centre, under the PLACES button row)
---------------------------------------------------------------------------

local BANNER_W, BANNER_H = 400, 78
local BANNER_SHOWN = UDim2.new(0.5, 0, 0, 76)
local BANNER_HIDDEN = UDim2.new(0.5, 0, 0, -BANNER_H - 20)

local banner = Instance.new("Frame")
banner.Name = "ZoneBanner"
banner.AnchorPoint = Vector2.new(0.5, 0)
banner.Position = BANNER_HIDDEN
banner.Size = UDim2.fromOffset(BANNER_W, BANNER_H)
banner.BackgroundColor3 = WHITE
banner.BackgroundTransparency = 0.08
banner.Visible = false
banner.ZIndex = 20
banner.Parent = root
corner(banner, 22)
local bannerStroke = stroke(banner, GOLD, 4)
gradient(banner, WHITE, SKY)

local bannerPin = makePin(banner, 30, GOLD, WHITE, 21)
bannerPin.AnchorPoint = Vector2.new(0, 0.5)
bannerPin.Position = UDim2.new(0, 18, 0.5, 0)

local bannerName = bold(banner, {
	Name = "ZoneName",
	Position = UDim2.fromOffset(62, 8),
	Size = UDim2.new(1, -80, 0, 38),
	TextXAlignment = Enum.TextXAlignment.Left,
	TextColor3 = GOLD,
	TextStrokeTransparency = 0.1,
	ZIndex = 21,
})
local bannerBlurb = text(banner, {
	Name = "Blurb",
	Position = UDim2.fromOffset(62, 46),
	Size = UDim2.new(1, -80, 0, 22),
	TextXAlignment = Enum.TextXAlignment.Left,
	TextColor3 = MUTED,
	ZIndex = 21,
})
local bannerToken = 0

local function setPinColor(pin: Frame, color: Color3)
	for _, part in pin:GetChildren() do
		if part:IsA("Frame") then
			part.BackgroundColor3 = color
		end
	end
end

local function showBanner(zone: Zone)
	bannerToken += 1
	local my = bannerToken
	bannerName.Text = zone.name
	bannerName.TextColor3 = zone.color
	bannerBlurb.Text = zone.blurb
	bannerStroke.Color = zone.color
	setPinColor(bannerPin, zone.color)
	banner.Visible = true
	banner.Position = BANNER_HIDDEN
	tween(banner, 0.45, { Position = BANNER_SHOWN }, Enum.EasingStyle.Back)
	task.delay(BANNER_SECONDS, function()
		if bannerToken ~= my then
			return
		end
		local t = tween(banner, 0.3, { Position = BANNER_HIDDEN }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
		t.Completed:Wait()
		if bannerToken == my then
			banner.Visible = false
		end
	end)
end

---------------------------------------------------------------------------
-- Places panel
---------------------------------------------------------------------------

local PANEL = Vector2.new(850, 488)
local HEADER_H = 80
local PAD = 16
local LIST_W = 430
local MAP_W = PANEL.X - LIST_W - PAD * 3 -- 372
local BODY_H = PANEL.Y - HEADER_H - PAD * 2 -- 376
local CARD_H = 84 -- x0.62 smallest fit = 52 px
local SHOWN = UDim2.fromScale(0.5, 0.5)
local HIDDEN = UDim2.fromScale(0.5, 1.6)

local backdrop = Instance.new("TextButton")
backdrop.Name = "Backdrop"
backdrop.Size = UDim2.fromScale(1, 1)
backdrop.BackgroundColor3 = NAVY
backdrop.BackgroundTransparency = 1
backdrop.AutoButtonColor = false
backdrop.Selectable = false
backdrop.Text = ""
backdrop.Visible = false
backdrop.ZIndex = 40
backdrop.Parent = root

local panel = Instance.new("Frame")
panel.Name = "PlacesPanel"
panel.AnchorPoint = Vector2.new(0.5, 0.5)
panel.Position = HIDDEN
panel.Size = UDim2.fromOffset(PANEL.X, PANEL.Y)
panel.BackgroundColor3 = WHITE
panel.Active = true -- taps on the panel itself don't fall through to the backdrop
panel.Visible = false
panel.ZIndex = 41
panel.Parent = root
corner(panel, 24)
stroke(panel, ROYAL_DARK, 4)
gradient(panel, WHITE, SKY)
fitToCanvas(panel, PANEL)

do
	local header = Instance.new("Frame")
	header.Name = "Header"
	header.Size = UDim2.new(1, 0, 0, HEADER_H)
	header.BackgroundColor3 = ROYAL
	header.ZIndex = 41
	header.Parent = panel
	corner(header, 24)
	gradient(header, WHITE, Color3.fromRGB(170, 190, 230))
	local squareOff = Instance.new("Frame")
	squareOff.Position = UDim2.new(0, 0, 1, -24)
	squareOff.Size = UDim2.new(1, 0, 0, 24)
	squareOff.BackgroundColor3 = ROYAL
	squareOff.BorderSizePixel = 0
	squareOff.ZIndex = 41
	squareOff.Parent = header
	gradient(squareOff, Color3.fromRGB(205, 218, 242), Color3.fromRGB(170, 190, 230))

	local pin = makePin(header, 34, GOLD, WHITE, 42)
	pin.AnchorPoint = Vector2.new(0, 0.5)
	pin.Position = UDim2.new(0, 22, 0.5, 0)
	bold(header, {
		Name = "Title",
		Position = UDim2.fromOffset(70, 14),
		Size = UDim2.fromOffset(200, 52),
		Text = "PLACES",
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 42,
	})
	bold(header, {
		Name = "Sub",
		Position = UDim2.fromOffset(270, 26),
		Size = UDim2.new(1, -380, 0, 30),
		Text = "Tap a place to go there!",
		TextXAlignment = Enum.TextXAlignment.Left,
		TextStrokeTransparency = 0.6,
		ZIndex = 42,
	})
end

local closeButton = Instance.new("TextButton")
closeButton.Name = "Close"
closeButton.AnchorPoint = Vector2.new(0.5, 0.5)
closeButton.Position = UDim2.new(1, -46, 0, HEADER_H / 2)
closeButton.Size = UDim2.fromOffset(72, 72)
closeButton.AutoButtonColor = false
closeButton.Font = FONT
closeButton.TextScaled = true
closeButton.Text = "X"
closeButton.TextColor3 = WHITE
closeButton.TextStrokeColor3 = NAVY
closeButton.TextStrokeTransparency = 0.55
closeButton.BackgroundColor3 = RED
closeButton.ZIndex = 43
closeButton.Parent = panel
corner(closeButton, 16)
stroke(closeButton, WHITE, 3)
do
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0.22, 0)
	pad.PaddingBottom = UDim.new(0.22, 0)
	pad.Parent = closeButton
end
juice(closeButton)

-- Zone cards ----------------------------------------------------------------

local list = Instance.new("ScrollingFrame")
list.Name = "Cards"
list.Position = UDim2.fromOffset(PAD, HEADER_H + PAD)
list.Size = UDim2.fromOffset(LIST_W, BODY_H)
list.BackgroundTransparency = 1
list.BorderSizePixel = 0
list.CanvasSize = UDim2.new()
list.AutomaticCanvasSize = Enum.AutomaticSize.Y
list.ScrollBarThickness = 8
list.ScrollBarImageColor3 = ROYAL
list.ScrollingDirection = Enum.ScrollingDirection.Y
list.Selectable = false
list.ZIndex = 41
list.Parent = panel
do
	local layout = Instance.new("UIListLayout")
	layout.SortOrder = Enum.SortOrder.LayoutOrder
	layout.Padding = UDim.new(0, 10)
	layout.Parent = list
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 4)
	pad.PaddingBottom = UDim.new(0, 4)
	pad.PaddingLeft = UDim.new(0, 4)
	pad.PaddingRight = UDim.new(0, 14)
	pad.Parent = list
end

local sorted = table.clone(Zones.list)
table.sort(sorted, function(a, b)
	return a.order < b.order
end)

type Card = { button: TextButton, goLabel: TextLabel, go: Frame, zone: Zone }
local cards: { Card } = {}
local travelTo: (zoneId: string) -> ()

for i, zone in sorted do
	local card = Instance.new("TextButton")
	card.Name = zone.id
	card.LayoutOrder = i
	card.Size = UDim2.new(1, 0, 0, CARD_H)
	card.AutoButtonColor = false
	card.Text = ""
	card.BackgroundColor3 = WHITE
	card.ZIndex = 42
	card.Parent = list
	corner(card, 18)
	stroke(card, zone.color, 3)

	local chip = Instance.new("Frame")
	chip.Name = "Chip"
	chip.AnchorPoint = Vector2.new(0, 0.5)
	chip.Position = UDim2.new(0, 12, 0.5, 0)
	chip.Size = UDim2.fromOffset(58, 58)
	chip.BackgroundColor3 = zone.color
	chip.ZIndex = 43
	chip.Parent = card
	corner(chip, 14)
	gradient(chip, WHITE, Color3.fromRGB(215, 215, 225))
	local chipPin = makePin(chip, 24, WHITE, zone.color, 44)
	chipPin.AnchorPoint = Vector2.new(0.5, 0.5)
	chipPin.Position = UDim2.fromScale(0.5, 0.5)

	text(card, {
		Name = "ZoneName",
		Position = UDim2.fromOffset(84, 10),
		Size = UDim2.new(1, -196, 0, 36),
		Text = zone.name,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 43,
	})
	text(card, {
		Name = "Blurb",
		Position = UDim2.fromOffset(84, 48),
		Size = UDim2.new(1, -196, 0, 24),
		Text = zone.blurb,
		TextColor3 = MUTED,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 43,
	})

	local go = Instance.new("Frame")
	go.Name = "Go"
	go.AnchorPoint = Vector2.new(1, 0.5)
	go.Position = UDim2.new(1, -12, 0.5, 0)
	go.Size = UDim2.fromOffset(96, 56)
	go.BackgroundColor3 = zone.color
	go.ZIndex = 43
	go.Parent = card
	corner(go, 16)
	stroke(go, WHITE, 3)
	gradient(go, WHITE, Color3.fromRGB(205, 205, 215))
	local goLabel = bold(go, {
		Name = "Label",
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.5),
		Size = UDim2.new(1, -16, 0, 30),
		Text = "GO",
		ZIndex = 44,
	})

	juice(card)
	card.Activated:Connect(function()
		travelTo(zone.id)
	end)
	table.insert(cards, { button = card, goLabel = goLabel, go = go, zone = zone })
end

-- Mini map ------------------------------------------------------------------

local map = Instance.new("Frame")
map.Name = "MiniMap"
map.Position = UDim2.fromOffset(PAD * 2 + LIST_W, HEADER_H + PAD)
map.Size = UDim2.fromOffset(MAP_W, BODY_H)
map.BackgroundColor3 = GRASS
map.ClipsDescendants = true
map.ZIndex = 41
map.Parent = panel
corner(map, 20)
stroke(map, ROYAL_DARK, 3)
gradient(map, WHITE, Color3.fromRGB(215, 230, 205))

local area = Instance.new("Frame")
area.Name = "Area"
area.Position = UDim2.fromOffset(6, 6)
area.Size = UDim2.new(1, -12, 1, -12)
area.BackgroundTransparency = 1
area.ZIndex = 41
area.Parent = map

local function toMap(x: number, z: number): Vector2
	return Vector2.new(
		math.clamp((x - MAP_MIN_X) / (MAP_MAX_X - MAP_MIN_X), 0, 1),
		math.clamp((z - MAP_MIN_Z) / (MAP_MAX_Z - MAP_MIN_Z), 0, 1)
	)
end

-- Bigger zones first so small ones sit on top and stay tappable.
local byArea = table.clone(Zones.list)
table.sort(byArea, function(a, b)
	local ra, rb = a.rect, b.rect
	return (ra[2] - ra[1]) * (ra[4] - ra[3]) > (rb[2] - rb[1]) * (rb[4] - rb[3])
end)

for i, zone in byArea do
	local r = zone.rect
	local a = toMap(r[1], r[3])
	local b = toMap(r[2], r[4])
	local spot = Instance.new("TextButton")
	spot.Name = zone.id
	spot.Position = UDim2.fromScale(a.X, a.Y)
	spot.Size = UDim2.fromScale(b.X - a.X, b.Y - a.Y)
	spot.BackgroundColor3 = zone.color
	spot.BackgroundTransparency = 0.12
	spot.AutoButtonColor = false
	spot.Selectable = false -- gamepad uses the cards
	spot.Text = ""
	spot.ZIndex = 42 + i
	spot.Parent = area
	corner(spot, 8)
	stroke(spot, WHITE, 2, 0.1)
	-- Name only where there is room to read it.
	local widthUnits = (b.X - a.X) * (MAP_W - 12)
	local heightUnits = (b.Y - a.Y) * (BODY_H - 12)
	if widthUnits >= 60 and heightUnits >= 40 then
		local label = bold(spot, {
			Name = "Label",
			AnchorPoint = Vector2.new(0.5, 0.5),
			Position = UDim2.fromScale(0.5, 0.5),
			Size = UDim2.new(1, -8, 0, math.min(24, heightUnits * 0.4)),
			Text = zone.name,
			ZIndex = 42 + i,
		})
		local limit = Instance.new("UITextSizeConstraint")
		limit.MaxTextSize = 18
		limit.Parent = label
	end
	spot.MouseEnter:Connect(function()
		spot.BackgroundTransparency = 0
	end)
	spot.MouseLeave:Connect(function()
		spot.BackgroundTransparency = 0.12
	end)
	spot.Activated:Connect(function()
		travelTo(zone.id)
	end)
end

local DOT_Z = 42 + #byArea + 5

-- Friends: gold dots, no names.
local friendDots: { [Player]: Frame } = {}
local function friendDot(other: Player): Frame
	local dot = friendDots[other]
	if dot then
		return dot
	end
	dot = Instance.new("Frame")
	dot.Name = "Friend"
	dot.AnchorPoint = Vector2.new(0.5, 0.5)
	dot.Size = UDim2.fromOffset(14, 14)
	dot.BackgroundColor3 = GOLD
	dot.ZIndex = DOT_Z
	dot.Visible = false
	dot.Parent = area
	round(dot)
	stroke(dot, NAVY, 2)
	friendDots[other] = dot
	return dot
end

-- You: a white dot with a nose that points the way you face.
local youDot = Instance.new("Frame")
youDot.Name = "You"
youDot.AnchorPoint = Vector2.new(0.5, 0.5)
youDot.Size = UDim2.fromOffset(22, 22)
youDot.BackgroundTransparency = 1
youDot.ZIndex = DOT_Z + 1
youDot.Parent = area
do
	local nose = Instance.new("Frame")
	nose.Name = "Nose"
	nose.AnchorPoint = Vector2.new(0.5, 0.5)
	nose.Position = UDim2.new(0.5, 0, 0, 1)
	nose.Size = UDim2.fromOffset(12, 12)
	nose.Rotation = 45
	nose.BackgroundColor3 = ROYAL_DARK
	nose.BorderSizePixel = 0
	nose.ZIndex = DOT_Z + 1
	nose.Parent = youDot
	corner(nose, 2)
	local body = Instance.new("Frame")
	body.Name = "Body"
	body.Size = UDim2.fromScale(1, 1)
	body.BackgroundColor3 = WHITE
	body.ZIndex = DOT_Z + 2
	body.Parent = youDot
	round(body)
	stroke(body, ROYAL_DARK, 3)
end

-- Legend (bottom-left of the map: open grass, no zone there).
do
	local legend = Instance.new("Frame")
	legend.Name = "Legend"
	legend.AnchorPoint = Vector2.new(0, 1)
	legend.Position = UDim2.new(0, 10, 1, -10)
	legend.Size = UDim2.fromOffset(92, 56)
	legend.BackgroundColor3 = WHITE
	legend.BackgroundTransparency = 0.2
	legend.ZIndex = DOT_Z + 3
	legend.Parent = map
	corner(legend, 10)
	local function row(y: number, color: Color3, label: string)
		local d = Instance.new("Frame")
		d.AnchorPoint = Vector2.new(0.5, 0.5)
		d.Position = UDim2.fromOffset(16, y)
		d.Size = UDim2.fromOffset(12, 12)
		d.BackgroundColor3 = color
		d.ZIndex = DOT_Z + 4
		d.Parent = legend
		round(d)
		stroke(d, NAVY, 2)
		text(legend, {
			AnchorPoint = Vector2.new(0, 0.5),
			Position = UDim2.fromOffset(30, y),
			Size = UDim2.fromOffset(56, 18),
			Text = label,
			TextXAlignment = Enum.TextXAlignment.Left,
			ZIndex = DOT_Z + 4,
		})
	end
	row(16, WHITE, "You")
	row(40, GOLD, "Friends")
end

---------------------------------------------------------------------------
-- Friends (Roblox friends only, checked on this client)
---------------------------------------------------------------------------

local friendOf: { [Player]: boolean } = {}

local function checkFriend(other: Player)
	if other == player then
		return
	end
	task.spawn(function()
		local ok, result = pcall(function()
			return player:IsFriendsWith(other.UserId)
		end)
		if other.Parent == Players then
			friendOf[other] = ok and result == true
		end
	end)
end

for _, other in Players:GetPlayers() do
	checkFriend(other)
end
Players.PlayerAdded:Connect(checkFriend)
Players.PlayerRemoving:Connect(function(other)
	friendOf[other] = nil
	local dot = friendDots[other]
	if dot then
		dot:Destroy()
		friendDots[other] = nil
	end
end)

local function rootOf(who: Player): BasePart?
	local character = who.Character
	local part = character and character:FindFirstChild("HumanoidRootPart")
	if part and part:IsA("BasePart") then
		return part
	end
	return nil
end

local function updateMapDots()
	local mine = rootOf(player)
	if mine then
		local p = toMap(mine.Position.X, mine.Position.Z)
		youDot.Visible = true
		youDot.Position = UDim2.fromScale(p.X, p.Y)
		local look = mine.CFrame.LookVector
		if math.abs(look.X) + math.abs(look.Z) > 0.01 then
			youDot.Rotation = math.deg(math.atan2(look.X, -look.Z))
		end
	else
		youDot.Visible = false
	end
	for other, isFriend in friendOf do
		local part = isFriend and rootOf(other)
		if part then
			local dot = friendDot(other)
			local p = toMap(part.Position.X, part.Position.Z)
			dot.Position = UDim2.fromScale(p.X, p.Y)
			dot.Visible = true
		elseif friendDots[other] then
			friendDots[other].Visible = false
		end
	end
end

---------------------------------------------------------------------------
-- Open / close
---------------------------------------------------------------------------

local isOpen = false
local mapLoop: RBXScriptConnection? = nil
local currentZoneId: string? = nil

local function refreshCards()
	for _, c in cards do
		local here = c.zone.id == currentZoneId
		c.goLabel.Text = if here then "HERE" else "GO"
	end
end

local function closePanel()
	if not isOpen then
		return
	end
	isOpen = false
	if mapLoop then
		mapLoop:Disconnect()
		mapLoop = nil
	end
	local selected = GuiService.SelectedObject
	if selected and selected:IsDescendantOf(panel) then
		GuiService.SelectedObject = nil
	end
	local t = tween(panel, 0.25, { Position = HIDDEN }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	t.Completed:Connect(function(state)
		if state == Enum.PlaybackState.Completed and not isOpen then
			panel.Visible = false
		end
	end)
	local b = tween(backdrop, 0.2, { BackgroundTransparency = 1 })
	b.Completed:Connect(function(state)
		if state == Enum.PlaybackState.Completed and not isOpen then
			backdrop.Visible = false
		end
	end)
end

local function openPanel()
	if isOpen or filming() then
		return
	end
	isOpen = true
	refreshCards()
	updateMapDots()
	backdrop.Visible = true
	tween(backdrop, 0.25, { BackgroundTransparency = 0.55 })
	panel.Visible = true
	panel.Position = HIDDEN
	tween(panel, 0.45, { Position = SHOWN }, Enum.EasingStyle.Back)
	mapLoop = RunService.Heartbeat:Connect(updateMapDots)
	-- Gamepad: start the selection on the first card.
	local lastInput = UserInputService:GetLastInputType()
	if GuiService.SelectedObject ~= nil or string.find(lastInput.Name, "Gamepad", 1, true) then
		GuiService.SelectedObject = if cards[1] then cards[1].button else closeButton
	end
end

placesButton.Activated:Connect(function()
	if isOpen then
		closePanel()
	else
		openPanel()
	end
end)
closeButton.Activated:Connect(closePanel)
backdrop.Activated:Connect(closePanel)

UserInputService.InputBegan:Connect(function(input, processed)
	local key = input.KeyCode
	if isOpen and (key == Enum.KeyCode.ButtonB or key == Enum.KeyCode.Escape) then
		closePanel()
		return
	end
	if processed or UserInputService:GetFocusedTextBox() then
		return
	end
	if key == Enum.KeyCode.M and placesButton.Visible then
		if isOpen then
			closePanel()
		else
			openPanel()
		end
	end
end)

---------------------------------------------------------------------------
-- Travel (fade to white, ask the server, fade back)
---------------------------------------------------------------------------

local travelRemote: RemoteEvent? = nil
local busy = false
local lastTrip = -math.huge
local reply: { result: string, extra: any }? = nil

travelTo = function(zoneId: string)
	local remote = travelRemote
	if not remote or busy or filming() then
		return
	end
	local since = os.clock() - lastTrip
	if since < COOLDOWN then
		showHint(string.format("Ready to travel in %d...", math.ceil(COOLDOWN - since)))
		return
	end
	busy = true
	closePanel()
	reply = nil
	fade.Visible = true
	fade.BackgroundTransparency = 1
	tween(fade, 0.25, { BackgroundTransparency = 0 }).Completed:Wait()
	remote:FireServer(zoneId)
	local started = os.clock()
	while reply == nil and os.clock() - started < 2 do
		task.wait()
	end
	local got = reply
	if got and got.result == "arrived" then
		lastTrip = os.clock()
		playChime()
		task.wait(0.15) -- let the camera catch up behind the white
	end
	tween(fade, 0.45, { BackgroundTransparency = 1 }).Completed:Wait()
	fade.Visible = false
	busy = false
	if got == nil then
		showHint("Hmm, try again!")
	elseif got.result == "wait" then
		local seconds = tonumber(got.extra) or COOLDOWN
		lastTrip = os.clock() - COOLDOWN + seconds
		showHint(string.format("Ready to travel in %d...", seconds))
	elseif got.result == "no" then
		showHint("Can't travel right now!")
	end
end

task.spawn(function()
	local remotes = ReplicatedStorage:WaitForChild("Remotes", 20)
	local found = remotes and remotes:WaitForChild("Travel", 20)
	if not (found and found:IsA("RemoteEvent")) then
		placesButton.Visible = false
		return
	end
	travelRemote = found
	found.OnClientEvent:Connect(function(result: any, extra: any)
		if typeof(result) == "string" then
			reply = { result = result, extra = extra }
		end
	end)
	placesButton.Visible = true
end)

---------------------------------------------------------------------------
-- Zone watcher (banner)
---------------------------------------------------------------------------

local spawnedAt = os.clock()
local lastShown: { [string]: number } = {}

player.CharacterAdded:Connect(function()
	spawnedAt = os.clock()
end)

task.spawn(function()
	while true do
		task.wait(CHECK_EVERY)
		local part = rootOf(player)
		if part then
			local zone = Zones.at(part.Position.X, part.Position.Z)
			local id = zone and zone.id
			if id ~= currentZoneId then
				currentZoneId = id
				if isOpen then
					refreshCards()
				end
				local now = os.clock()
				if
					zone
					and now - spawnedAt >= SPAWN_QUIET
					and not filming()
					and now - (lastShown[zone.id] or -math.huge) > 8
				then
					lastShown[zone.id] = now
					showBanner(zone)
				end
			end
		end
	end
end)

---------------------------------------------------------------------------
-- Filming + screen size
---------------------------------------------------------------------------

local function applyFilming()
	local on = filming()
	root.Visible = not on
	if on then
		closePanel()
		bannerToken += 1
		banner.Visible = false
		hint.Visible = false
	end
end
workspace:GetAttributeChangedSignal("FilmScene"):Connect(applyFilming)
applyFilming()

local function watchCamera()
	local camera = workspace.CurrentCamera
	if camera then
		camera:GetPropertyChangedSignal("ViewportSize"):Connect(updateScale)
	end
	updateScale()
end
workspace:GetPropertyChangedSignal("CurrentCamera"):Connect(watchCamera)
watchCamera()
