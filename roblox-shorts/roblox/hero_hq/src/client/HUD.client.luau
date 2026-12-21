--[[
	HUD
	---
	The player's on-screen buttons and panels:
	  * CODES       - the secret-code box (also opens from the kiosk in the plaza)
	  * COLLECTION  - 4 slots: Gloom's Shadow Bat plus locked silhouettes for future episodes
	  * PET ON/OFF  - shows once you own a pet
	  * a big reward popup (with confetti) when a code works
	  * a 3-step "how to play" guide on the first visit of a session

	The client never decides anything important: it sends the typed code to
	the server and shows whatever the server answers.

	Style (shared with GlowQuests): royal blue, sunny gold and white, rounded
	panels with soft outlines and gentle gradients, FredokaOne everywhere.
	Mobile first: one UIScale for the whole screen (never below 0.75, and every
	button is at least 60 units tall, so touch targets stay >= 44 px). Nothing
	sits in the bottom-left thumbstick area or the bottom-right jump button.
]]

local Debris = game:GetService("Debris")
local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")
local UserInputService = game:GetService("UserInputService")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Items = require(Shared:WaitForChild("Items"))
local PetModels = require(Shared:WaitForChild("PetModels"))
local HeldModels = require(Shared:WaitForChild("HeldModels"))
local QuestSpots = require(Shared:WaitForChild("QuestSpots"))

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local redeemCode = remotes:WaitForChild("RedeemCode") :: RemoteFunction
local getProfile = remotes:WaitForChild("GetProfile") :: RemoteFunction
local profileChanged = remotes:WaitForChild("ProfileChanged") :: RemoteEvent
local setPetEquipped = remotes:WaitForChild("SetPetEquipped") :: RemoteEvent

---------------------------------------------------------------------------
-- Brightville style
---------------------------------------------------------------------------

local ROYAL = Color3.fromRGB(45, 110, 220)
local ROYAL_DARK = Color3.fromRGB(24, 58, 150)
local NAVY = Color3.fromRGB(22, 32, 72)
local SKY = Color3.fromRGB(225, 236, 255)
local GOLD = Color3.fromRGB(255, 196, 46)
local GOLD_LIGHT = Color3.fromRGB(255, 232, 140)
local WHITE = Color3.fromRGB(255, 255, 255)
local GREEN = Color3.fromRGB(60, 196, 105)
local RED = Color3.fromRGB(232, 78, 78)
local MUTED = Color3.fromRGB(88, 100, 140)
local FONT = Enum.Font.FredokaOne

local BUTTON_H = 60 -- x0.75 minimum scale = 45 px touch target
local CLICK_SOUND = "rbxassetid://15675055424" -- "Roblox_UI_Cute_Pop", creator: Roblox (id 1)
local CHIME_SOUND = "rbxasset://sounds/electronicpingshort.wav" -- ships with the Roblox client

local profile = { owned = {} :: { [string]: boolean }, equipped = nil :: string?, persistent = true }

local function filming(): boolean
	return workspace:GetAttribute("FilmScene") == true
end

---------------------------------------------------------------------------
-- Sounds
---------------------------------------------------------------------------

local function playSound(id: string, speed: number, volume: number)
	local sound = Instance.new("Sound")
	sound.SoundId = id
	sound.Volume = volume
	sound.PlaybackSpeed = speed
	sound.Parent = SoundService
	SoundService:PlayLocalSound(sound)
	Debris:AddItem(sound, 4)
end

local function playClick()
	playSound(CLICK_SOUND, 0.95 + math.random() * 0.1, 0.5)
end

local function playFanfare()
	playSound(CHIME_SOUND, 1.0, 0.55)
	task.delay(0.14, playSound, CHIME_SOUND, 1.25, 0.55)
	task.delay(0.28, playSound, CHIME_SOUND, 1.5, 0.6)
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

-- A gentle top-to-bottom gradient (UIGradient multiplies the background colour).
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

local BUTTON_STYLES: { [string]: { bg: Color3, fg: Color3, edge: Color3 } } = {
	gold = { bg = GOLD, fg = NAVY, edge = Color3.fromRGB(170, 110, 10) },
	royal = { bg = ROYAL, fg = WHITE, edge = ROYAL_DARK },
	green = { bg = GREEN, fg = WHITE, edge = Color3.fromRGB(28, 120, 60) },
	red = { bg = RED, fg = WHITE, edge = Color3.fromRGB(150, 40, 40) },
	white = { bg = WHITE, fg = ROYAL_DARK, edge = ROYAL },
	gray = { bg = Color3.fromRGB(150, 156, 175), fg = WHITE, edge = Color3.fromRGB(90, 96, 115) },
}

-- Hover grows a little, press squishes, release pops back with a soft click.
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
			to(1.06)
		end
	end)
	b.MouseLeave:Connect(function()
		hovering = false
		to(1)
	end)
	b.MouseButton1Down:Connect(function()
		tween(scale, 0.07, { Scale = 0.92 })
	end)
	b.MouseButton1Up:Connect(function()
		to(if hovering then 1.06 else 1, 0.2)
	end)
	b.Activated:Connect(function()
		playClick()
		if UserInputService:GetLastInputType() == Enum.UserInputType.Touch then
			hovering = false
			to(1, 0.2)
		end
	end)
end

local function setButtonStyle(b: TextButton, styleName: string)
	local style = BUTTON_STYLES[styleName] or BUTTON_STYLES.gold
	b.BackgroundColor3 = style.bg
	b.TextColor3 = style.fg
	local edge = b:FindFirstChild("Edge")
	if edge and edge:IsA("UIStroke") then
		edge.Color = style.edge
	end
	b.TextStrokeTransparency = if style.fg == WHITE then 0.55 else 1
end

-- Buttons are centre-anchored so the juice scales from the middle.
local function button(parent: Instance, label: string, styleName: string, size: UDim2, centre: UDim2): TextButton
	local b = Instance.new("TextButton")
	b.Name = label
	b.AnchorPoint = Vector2.new(0.5, 0.5)
	b.Position = centre
	b.Size = size
	b.AutoButtonColor = false
	b.Font = FONT
	b.TextScaled = true
	b.Text = label
	b.TextStrokeColor3 = NAVY
	b.Parent = parent
	corner(b, 16)
	local edge = stroke(b, WHITE, 3)
	edge.Name = "Edge"
	gradient(b, WHITE, Color3.fromRGB(205, 205, 215))
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0.2, 0)
	pad.PaddingBottom = UDim.new(0.2, 0)
	pad.PaddingLeft = UDim.new(0, 12)
	pad.PaddingRight = UDim.new(0, 12)
	pad.Parent = b
	setButtonStyle(b, styleName)
	juice(b)
	return b
end

---------------------------------------------------------------------------
-- Screen setup + mobile scale
---------------------------------------------------------------------------

local gui = Instance.new("ScreenGui")
gui.Name = "HeroHQ_HUD"
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.DisplayOrder = 4 -- above the Glow bar (2) and the city buttons (3), so popups sit on top
gui.Parent = player:WaitForChild("PlayerGui")

local uiScale = Instance.new("UIScale")
uiScale.Parent = gui

-- `canvas` is the screen size in UI units (pixels / scale). On a 667x375 phone
-- (about 667x317 under the top bar) the scale is 0.75 and the canvas is ~889x423.
local canvas = Vector2.new(1000, 640)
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
	local scale = math.clamp(math.min(size.Y / 640, size.X / 1000), 0.75, 1.25)
	uiScale.Scale = scale
	canvas = size / scale
	for _, callback in fitCallbacks do
		callback()
	end
end

-- Keeps a centred panel inside the canvas on very small screens.
local function fitToCanvas(frame: GuiObject, designSize: Vector2)
	local fit = Instance.new("UIScale")
	fit.Parent = frame
	table.insert(fitCallbacks, function()
		fit.Scale = math.min(1, (canvas.X * 0.95) / designSize.X, (canvas.Y * 0.95) / designSize.Y)
	end)
end

---------------------------------------------------------------------------
-- Left-side button column (vertically centred a bit high: clear of the
-- thumbstick in the bottom-left corner)
---------------------------------------------------------------------------

local COLUMN_W = 176
local column = Instance.new("Frame")
column.Name = "Buttons"
column.AnchorPoint = Vector2.new(0, 0.5)
column.Position = UDim2.new(0, 14, 0.42, 0)
column.Size = UDim2.fromOffset(COLUMN_W, BUTTON_H * 3 + 24)
column.BackgroundTransparency = 1
column.Parent = gui

local function columnSlot(index: number): UDim2
	return UDim2.fromOffset(COLUMN_W / 2, BUTTON_H / 2 + (index - 1) * (BUTTON_H + 12))
end

local codesButton = button(column, "CODES", "gold", UDim2.fromOffset(COLUMN_W, BUTTON_H), columnSlot(1))
local collectionButton = button(column, "COLLECTION", "royal", UDim2.fromOffset(COLUMN_W, BUTTON_H), columnSlot(2))
local petButton = button(column, "PET: ON", "royal", UDim2.fromOffset(COLUMN_W, BUTTON_H), columnSlot(3))
petButton.BackgroundColor3 = Color3.fromRGB(120, 86, 200)
petButton.Visible = false

-- A little gold "NEW" dot that can pulse on the CODES button (used by the guide).
local codesDot = Instance.new("Frame")
codesDot.Name = "Dot"
codesDot.AnchorPoint = Vector2.new(0.5, 0.5)
codesDot.Position = UDim2.new(1, -4, 0, 4)
codesDot.Size = UDim2.fromOffset(20, 20)
codesDot.BackgroundColor3 = RED
codesDot.Visible = false
codesDot.ZIndex = 3
codesDot.Parent = codesButton
round(codesDot)
stroke(codesDot, WHITE, 3)

---------------------------------------------------------------------------
-- Confetti (Frames, simulated every frame for a smooth fall)
---------------------------------------------------------------------------

local confettiLayer = Instance.new("Frame")
confettiLayer.Name = "Confetti"
confettiLayer.Size = UDim2.fromScale(1, 1)
confettiLayer.BackgroundTransparency = 1
confettiLayer.ZIndex = 50
confettiLayer.Parent = gui

local CONFETTI_COLORS = { GOLD, GOLD_LIGHT, ROYAL, WHITE, Color3.fromRGB(120, 180, 255), Color3.fromRGB(255, 150, 60) }
type Bit = { frame: Frame, x: number, y: number, vx: number, vy: number, spin: number, age: number, life: number }
local bits: { Bit } = {}

local function confetti(count: number, origin: Vector2?)
	for _ = 1, count do
		local frame = Instance.new("Frame")
		frame.AnchorPoint = Vector2.new(0.5, 0.5)
		frame.BorderSizePixel = 0
		frame.BackgroundColor3 = CONFETTI_COLORS[math.random(1, #CONFETTI_COLORS)]
		if math.random() < 0.3 then
			frame.Size = UDim2.fromOffset(12, 12)
			round(frame)
		else
			frame.Size = UDim2.fromOffset(math.random(8, 12), math.random(14, 22))
			corner(frame, 3)
		end
		frame.Rotation = math.random(0, 360)
		frame.ZIndex = 50
		frame.Parent = confettiLayer
		local x, y, vx, vy
		if origin then
			local angle = math.random() * math.pi * 2
			local speed = 260 + math.random() * 420
			x, y = origin.X, origin.Y
			vx, vy = math.cos(angle) * speed, math.sin(angle) * speed - 380
		else
			x, y = math.random() * canvas.X, -20 - math.random() * 120
			vx, vy = (math.random() - 0.5) * 120, 80 + math.random() * 120
		end
		table.insert(bits, {
			frame = frame,
			x = x,
			y = y,
			vx = vx,
			vy = vy,
			spin = (math.random() - 0.5) * 720,
			age = 0,
			life = 2.4 + math.random() * 1.2,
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

---------------------------------------------------------------------------
-- Panels (slide up from below, dim backdrop, tap outside to close)
---------------------------------------------------------------------------

local backdrop = Instance.new("TextButton")
backdrop.Name = "Backdrop"
backdrop.Size = UDim2.fromScale(1, 1)
backdrop.BackgroundColor3 = NAVY
backdrop.BackgroundTransparency = 1
backdrop.AutoButtonColor = false
backdrop.Text = ""
backdrop.Visible = false
backdrop.ZIndex = 10
backdrop.Parent = gui

local SHOWN = UDim2.fromScale(0.5, 0.5)
local HIDDEN = UDim2.fromScale(0.5, 1.6)

type Panel = { frame: Frame, close: TextButton, body: Frame }

local function makePanel(name: string, title: string, size: Vector2): Panel
	local frame = Instance.new("Frame")
	frame.Name = name
	frame.AnchorPoint = Vector2.new(0.5, 0.5)
	frame.Position = HIDDEN
	frame.Size = UDim2.fromOffset(size.X, size.Y)
	frame.BackgroundColor3 = WHITE
	frame.Visible = false
	frame.ZIndex = 11
	frame.Parent = gui
	corner(frame, 24)
	stroke(frame, ROYAL_DARK, 4)
	gradient(frame, WHITE, SKY)
	fitToCanvas(frame, size)

	-- Royal header band.
	local header = Instance.new("Frame")
	header.Name = "Header"
	header.Size = UDim2.new(1, 0, 0, 76)
	header.BackgroundColor3 = ROYAL
	header.ZIndex = 11
	header.Parent = frame
	corner(header, 24)
	gradient(header, Color3.fromRGB(255, 255, 255), Color3.fromRGB(170, 190, 230))
	local squareOff = Instance.new("Frame") -- squares the band's bottom corners
	squareOff.Position = UDim2.new(0, 0, 1, -24)
	squareOff.Size = UDim2.new(1, 0, 0, 24)
	squareOff.BackgroundColor3 = ROYAL
	squareOff.BorderSizePixel = 0
	squareOff.ZIndex = 11
	squareOff.Parent = header
	gradient(squareOff, Color3.fromRGB(205, 218, 242), Color3.fromRGB(170, 190, 230))

	bold(header, {
		Name = "Title",
		Position = UDim2.new(0, 22, 0, 14),
		Size = UDim2.new(1, -120, 0, 48),
		Text = title,
		TextXAlignment = Enum.TextXAlignment.Left,
		ZIndex = 12,
	})

	local close = button(frame, "X", "red", UDim2.fromOffset(BUTTON_H, BUTTON_H), UDim2.new(1, -42, 0, 38))
	close.ZIndex = 13

	local body = Instance.new("Frame")
	body.Name = "Body"
	body.Position = UDim2.fromOffset(0, 76)
	body.Size = UDim2.new(1, 0, 1, -76)
	body.BackgroundTransparency = 1
	body.ZIndex = 11
	body.Parent = frame

	return { frame = frame, close = close, body = body }
end

local currentPanel: Frame? = nil

local function showBackdrop(on: boolean)
	if on then
		backdrop.Visible = true
		tween(backdrop, 0.25, { BackgroundTransparency = 0.55 })
	else
		local t = tween(backdrop, 0.2, { BackgroundTransparency = 1 })
		t.Completed:Connect(function(state)
			if state == Enum.PlaybackState.Completed and currentPanel == nil then
				backdrop.Visible = false
			end
		end)
	end
end

local function slideIn(frame: Frame)
	frame.Visible = true
	frame.Position = HIDDEN
	tween(frame, 0.45, { Position = SHOWN }, Enum.EasingStyle.Back)
end

local function slideOut(frame: Frame)
	local t = tween(frame, 0.25, { Position = HIDDEN }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	t.Completed:Connect(function(state)
		if state == Enum.PlaybackState.Completed and currentPanel ~= frame then
			frame.Visible = false
		end
	end)
end

local function openOnly(target: Frame?)
	if currentPanel == target then
		return
	end
	local previous = currentPanel
	currentPanel = target
	if previous then
		slideOut(previous)
	end
	if target then
		slideIn(target)
	end
	if (previous == nil) ~= (target == nil) then
		showBackdrop(target ~= nil)
	end
end

backdrop.Activated:Connect(function()
	openOnly(nil)
end)

-- Fills a ViewportFrame with a slowly-turning preview of an item.
local function fillViewport(viewport: ViewportFrame, itemId: string): Model?
	local preview = PetModels.build(itemId, { anchored = true }) or HeldModels.build(itemId, { anchored = true })
	if not preview then
		return nil
	end
	preview:PivotTo(CFrame.new())
	preview.Parent = viewport
	local camera = Instance.new("Camera")
	camera.FieldOfView = 40
	-- Frame the whole pet, whatever its size (part pet ~1.5 studs, mesh pet ~2).
	local fit = math.max(preview:GetExtentsSize().Magnitude / 1.9, 1)
	camera.CFrame = CFrame.lookAt(Vector3.new(1.2, 0.8, -3.6) * fit, Vector3.new(0, 0.1, 0))
	camera.Parent = viewport
	viewport.CurrentCamera = camera
	return preview
end

---------------------------------------------------------------------------
-- Code panel
---------------------------------------------------------------------------

local CODE_SIZE = Vector2.new(460, 340)
local code = makePanel("CodePanel", "SECRET CODE", CODE_SIZE)
local codePanel = code.frame

text(code.body, {
	Position = UDim2.fromOffset(24, 10),
	Size = UDim2.new(1, -48, 0, 44),
	Text = "Got a secret code from a Blokko video? Enter it here!",
	TextColor3 = MUTED,
	TextWrapped = true,
	ZIndex = 12,
})

local codeBox = Instance.new("TextBox")
codeBox.Name = "CodeBox"
codeBox.AnchorPoint = Vector2.new(0.5, 0)
codeBox.Position = UDim2.new(0.5, 0, 0, 62)
codeBox.Size = UDim2.new(1, -48, 0, 64)
codeBox.BackgroundColor3 = WHITE
codeBox.ClearTextOnFocus = false
codeBox.Font = FONT
codeBox.PlaceholderText = "TYPE CODE HERE"
codeBox.PlaceholderColor3 = Color3.fromRGB(165, 175, 200)
codeBox.Text = ""
codeBox.TextColor3 = NAVY
codeBox.TextScaled = true
codeBox.ZIndex = 12
codeBox.Parent = code.body
corner(codeBox, 16)
local codeBoxStroke = stroke(codeBox, ROYAL, 3)
do
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 12)
	pad.PaddingBottom = UDim.new(0, 12)
	pad.PaddingLeft = UDim.new(0, 14)
	pad.PaddingRight = UDim.new(0, 14)
	pad.Parent = codeBox
end

local redeemButton = button(code.body, "REDEEM!", "gold", UDim2.new(1, -48, 0, 64), UDim2.new(0.5, 0, 0, 170))
redeemButton.ZIndex = 12

local statusPill = Instance.new("Frame")
statusPill.Name = "Status"
statusPill.AnchorPoint = Vector2.new(0.5, 0)
statusPill.Position = UDim2.new(0.5, 0, 0, 214)
statusPill.Size = UDim2.new(1, -48, 0, 40)
statusPill.BackgroundColor3 = GREEN
statusPill.BackgroundTransparency = 1
statusPill.ZIndex = 12
statusPill.Parent = code.body
corner(statusPill, 14)
local statusLabel = text(statusPill, {
	Position = UDim2.fromOffset(12, 6),
	Size = UDim2.new(1, -24, 1, -12),
	Text = "",
	TextColor3 = WHITE,
	TextWrapped = true,
	ZIndex = 13,
})

local function setStatus(kind: "none" | "ok" | "error" | "busy", message: string)
	statusLabel.Text = message
	if kind == "none" then
		statusPill.BackgroundTransparency = 1
		codeBoxStroke.Color = ROYAL
		return
	end
	local color = if kind == "ok" then GREEN elseif kind == "error" then RED else ROYAL
	statusPill.BackgroundColor3 = color
	statusPill.BackgroundTransparency = 0
	codeBoxStroke.Color = if kind == "busy" then ROYAL else color
	statusPill.Size = UDim2.new(1, -60, 0, 34)
	tween(statusPill, 0.25, { Size = UDim2.new(1, -48, 0, 40) }, Enum.EasingStyle.Back)
end

local shaking = false
local function shake(target: GuiObject)
	if shaking then
		return
	end
	shaking = true
	local home = target.Position
	task.spawn(function()
		for _, dx in { 12, -10, 8, -6, 3, 0 } do
			tween(target, 0.04, { Position = home + UDim2.fromOffset(dx, 0) })
			task.wait(0.045)
		end
		target.Position = home
		shaking = false
	end)
end

-- Keep the box short and letters/numbers only (the server checks again).
codeBox:GetPropertyChangedSignal("Text"):Connect(function()
	local cleaned = string.sub(string.upper((string.gsub(codeBox.Text, "[^%w]", ""))), 1, 20)
	if cleaned ~= codeBox.Text then
		codeBox.Text = cleaned
	end
	if codeBoxStroke.Color == RED then
		setStatus("none", "")
	end
end)

---------------------------------------------------------------------------
-- Reward popup (code worked)
---------------------------------------------------------------------------

local POPUP_SIZE = Vector2.new(460, 430)
local popupDim = Instance.new("Frame")
popupDim.Name = "RewardDim"
popupDim.Size = UDim2.fromScale(1, 1)
popupDim.BackgroundColor3 = NAVY
popupDim.BackgroundTransparency = 1
popupDim.Visible = false
popupDim.ZIndex = 20
popupDim.Parent = gui

local popupHolder = Instance.new("Frame") -- carries the fit-to-screen scale
popupHolder.Name = "RewardPopup"
popupHolder.AnchorPoint = Vector2.new(0.5, 0.5)
popupHolder.Position = SHOWN
popupHolder.Size = UDim2.fromOffset(POPUP_SIZE.X, POPUP_SIZE.Y)
popupHolder.BackgroundTransparency = 1
popupHolder.Visible = false
popupHolder.ZIndex = 21
popupHolder.Parent = gui
fitToCanvas(popupHolder, POPUP_SIZE)

local popup = Instance.new("Frame") -- carries the pop-in scale
popup.Name = "Card"
popup.AnchorPoint = Vector2.new(0.5, 0.5)
popup.Position = UDim2.fromScale(0.5, 0.5)
popup.Size = UDim2.fromScale(1, 1)
popup.BackgroundColor3 = WHITE
popup.ZIndex = 21
popup.Parent = popupHolder
corner(popup, 28)
stroke(popup, GOLD, 5)
gradient(popup, WHITE, Color3.fromRGB(255, 244, 205))
local popupPop = Instance.new("UIScale")
popupPop.Parent = popup

-- Sun rays behind the prize: thin bars through the centre, each turned on its own.
local raysHolder = Instance.new("Frame")
raysHolder.AnchorPoint = Vector2.new(0.5, 0.5)
raysHolder.Position = UDim2.new(0.5, 0, 0, 176)
raysHolder.Size = UDim2.fromOffset(10, 10)
raysHolder.BackgroundTransparency = 1
raysHolder.ZIndex = 21
raysHolder.Parent = popup
local rays: { Frame } = {}
for i = 1, 8 do
	local ray = Instance.new("Frame")
	ray.AnchorPoint = Vector2.new(0.5, 0.5)
	ray.Position = UDim2.fromScale(0.5, 0.5)
	ray.Size = UDim2.fromOffset(300, 34)
	ray.BackgroundColor3 = GOLD_LIGHT
	ray.BackgroundTransparency = 0.45
	ray.BorderSizePixel = 0
	ray.Rotation = (i - 1) * 22.5
	ray.ZIndex = 21
	ray.Parent = raysHolder
	local fade = Instance.new("UIGradient")
	fade.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1),
		NumberSequenceKeypoint.new(0.5, 0),
		NumberSequenceKeypoint.new(1, 1),
	})
	fade.Parent = ray
	rays[i] = ray
end

local popupTitle = bold(popup, {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, -30),
	Size = UDim2.fromOffset(380, 72),
	Text = "NEW PET!",
	TextColor3 = GOLD,
	TextStrokeTransparency = 0,
	ZIndex = 24,
})
local popupViewport = Instance.new("ViewportFrame")
popupViewport.AnchorPoint = Vector2.new(0.5, 0.5)
popupViewport.Position = UDim2.new(0.5, 0, 0, 176)
popupViewport.Size = UDim2.fromOffset(210, 210)
popupViewport.BackgroundTransparency = 1
popupViewport.Ambient = Color3.fromRGB(200, 200, 215)
popupViewport.LightColor = Color3.fromRGB(255, 240, 210)
popupViewport.ZIndex = 22
popupViewport.Parent = popup
local popupGlowBadge = bold(popup, {
	AnchorPoint = Vector2.new(0.5, 0.5),
	Position = UDim2.new(0.5, 0, 0, 176),
	Size = UDim2.fromOffset(150, 150),
	BackgroundTransparency = 0,
	BackgroundColor3 = GOLD,
	Text = "GLOW!",
	TextColor3 = NAVY,
	TextStrokeTransparency = 1,
	Visible = false,
	ZIndex = 22,
})
round(popupGlowBadge)
stroke(popupGlowBadge, WHITE, 5)
local popupMessage = text(popup, {
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, 290),
	Size = UDim2.new(1, -48, 0, 50),
	Text = "",
	TextWrapped = true,
	ZIndex = 23,
})
local popupOk = button(popup, "AWESOME!", "gold", UDim2.fromOffset(240, 64), UDim2.new(0.5, 0, 1, -48))
popupOk.ZIndex = 24

local popupModel: Model? = nil
local popupOpen = false

local function closePopup()
	if not popupOpen then
		return
	end
	popupOpen = false
	tween(popupDim, 0.2, { BackgroundTransparency = 1 })
	local t = tween(popupPop, 0.2, { Scale = 0 }, Enum.EasingStyle.Back, Enum.EasingDirection.In)
	t.Completed:Connect(function()
		if not popupOpen then
			popupHolder.Visible = false
			popupDim.Visible = false
		end
	end)
end

local function showReward(message: string, itemId: string?)
	if popupModel then
		popupModel:Destroy()
		popupModel = nil
	end
	for _, child in popupViewport:GetChildren() do
		child:Destroy()
	end
	local item = if itemId then Items.byId[itemId] else nil
	if item then
		popupModel = fillViewport(popupViewport, item.id)
	end
	popupViewport.Visible = popupModel ~= nil
	popupGlowBadge.Visible = popupModel == nil
	popupTitle.Text = if item and item.kind == "Pet" then "NEW PET!" elseif item then "NEW ITEM!" else "CODE WORKS!"
	popupMessage.Text = message

	popupOpen = true
	popupDim.Visible = true
	popupDim.BackgroundTransparency = 1
	tween(popupDim, 0.3, { BackgroundTransparency = 0.45 })
	popupHolder.Visible = true
	popupPop.Scale = 0.2
	tween(popupPop, 0.55, { Scale = 1 }, Enum.EasingStyle.Back)
	playFanfare()
	confetti(70, Vector2.new(canvas.X / 2, canvas.Y / 2))
	task.delay(0.25, confetti, 50, nil)
end

popupOk.Activated:Connect(closePopup)

RunService.RenderStepped:Connect(function(dt)
	if not popupHolder.Visible then
		return
	end
	for i, ray in rays do
		ray.Rotation = (ray.Rotation + dt * 18) % 360
		ray.BackgroundTransparency = 0.45 + math.sin(os.clock() * 2 + i) * 0.12
	end
	if popupModel then
		popupModel:PivotTo(popupModel:GetPivot() * CFrame.Angles(0, dt * 1.4, 0))
	end
end)

---------------------------------------------------------------------------
-- Collection panel
---------------------------------------------------------------------------

local CELL = Vector2.new(134, 300)
local COLLECTION_SIZE = Vector2.new(CELL.X * 4 + 12 * 3 + 48, 76 + 18 + CELL.Y + 20)
local collection = makePanel("CollectionPanel", "COLLECTION", COLLECTION_SIZE)
local collectionPanel = collection.frame

local countChip = bold(collection.frame, {
	AnchorPoint = Vector2.new(1, 0.5),
	Position = UDim2.new(1, -90, 0, 38),
	Size = UDim2.fromOffset(96, 38),
	BackgroundTransparency = 0,
	BackgroundColor3 = GOLD,
	Text = "0 / 4",
	TextColor3 = NAVY,
	TextStrokeTransparency = 1,
	ZIndex = 13,
})
corner(countChip, 19)
stroke(countChip, WHITE, 3)
do
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 6)
	pad.PaddingBottom = UDim.new(0, 6)
	pad.Parent = countChip
end

local grid = Instance.new("Frame")
grid.Position = UDim2.fromOffset(24, 18)
grid.Size = UDim2.new(1, -48, 0, CELL.Y)
grid.BackgroundTransparency = 1
grid.ZIndex = 11
grid.Parent = collection.body
local gridLayout = Instance.new("UIGridLayout")
gridLayout.CellSize = UDim2.fromOffset(CELL.X, CELL.Y)
gridLayout.CellPadding = UDim2.fromOffset(12, 12)
gridLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
gridLayout.SortOrder = Enum.SortOrder.LayoutOrder
gridLayout.Parent = grid

type Slot = {
	frame: Frame,
	frameGradient: UIGradient,
	frameStroke: UIStroke,
	viewport: ViewportFrame,
	mystery: TextLabel,
	lockChip: TextLabel,
	nameLabel: TextLabel,
	hintLabel: TextLabel,
	equipButton: TextButton,
	model: Model?,
}
local slots: { Slot } = {}

for index = 1, Items.SLOT_COUNT do
	local frame = Instance.new("Frame")
	frame.LayoutOrder = index
	frame.BackgroundColor3 = WHITE
	frame.ZIndex = 12
	frame.Parent = grid
	corner(frame, 18)
	local frameStroke = stroke(frame, ROYAL, 3)
	local frameGradient = gradient(frame, WHITE, SKY)

	-- Square preview window.
	local window = Instance.new("Frame")
	window.Position = UDim2.fromOffset(8, 8)
	window.Size = UDim2.new(1, -16, 0, CELL.X - 16)
	window.BackgroundColor3 = ROYAL_DARK
	window.ZIndex = 12
	window.Parent = frame
	corner(window, 14)
	gradient(window, Color3.fromRGB(140, 170, 255), Color3.fromRGB(255, 255, 255))
	local aspect = Instance.new("UIAspectRatioConstraint")
	aspect.AspectRatio = 1
	aspect.Parent = window

	local viewport = Instance.new("ViewportFrame")
	viewport.Size = UDim2.fromScale(1, 1)
	viewport.BackgroundTransparency = 1
	viewport.Ambient = Color3.fromRGB(180, 180, 200)
	viewport.LightColor = Color3.fromRGB(255, 240, 210)
	viewport.ZIndex = 13
	viewport.Visible = false
	viewport.Parent = window

	-- For slots with no item yet: a dark "?" silhouette.
	local mystery = bold(window, {
		AnchorPoint = Vector2.new(0.5, 0.5),
		Position = UDim2.fromScale(0.5, 0.52),
		Size = UDim2.fromScale(0.62, 0.62),
		BackgroundTransparency = 0,
		BackgroundColor3 = Color3.fromRGB(14, 20, 48),
		Text = "?",
		TextColor3 = Color3.fromRGB(70, 86, 140),
		TextStrokeTransparency = 1,
		ZIndex = 13,
	})
	round(mystery)

	local lockChip = bold(window, {
		AnchorPoint = Vector2.new(0.5, 1),
		Position = UDim2.new(0.5, 0, 1, -6),
		Size = UDim2.fromOffset(84, 24),
		BackgroundTransparency = 0,
		BackgroundColor3 = NAVY,
		Text = "LOCKED",
		TextColor3 = GOLD_LIGHT,
		TextStrokeTransparency = 1,
		ZIndex = 14,
	})
	corner(lockChip, 12)

	local nameLabel = text(frame, {
		Position = UDim2.fromOffset(8, CELL.X - 2),
		Size = UDim2.new(1, -16, 0, 36),
		Text = "???",
		TextWrapped = true,
		ZIndex = 13,
	})
	local hintLabel = text(frame, {
		Position = UDim2.fromOffset(10, CELL.X + 36),
		Size = UDim2.new(1, -20, 0, 56),
		Text = "Find the code in a Blokko video",
		TextColor3 = MUTED,
		TextWrapped = true,
		ZIndex = 13,
	})
	local equipButton =
		button(frame, "EQUIP", "green", UDim2.new(1, -16, 0, BUTTON_H), UDim2.new(0.5, 0, 1, -8 - BUTTON_H / 2))
	equipButton.ZIndex = 14
	equipButton.Visible = false

	slots[index] = {
		frame = frame,
		frameGradient = frameGradient,
		frameStroke = frameStroke,
		viewport = viewport,
		mystery = mystery,
		lockChip = lockChip,
		nameLabel = nameLabel,
		hintLabel = hintLabel,
		equipButton = equipButton,
		model = nil,
	}
end

local function refreshCollection()
	local ownedCount = 0
	for index, slot in slots do
		local item = Items.bySlot[index]
		local owned = item ~= nil and profile.owned[item.id] == true
		if item and not slot.model then
			slot.model = fillViewport(slot.viewport, item.id)
		end
		if owned and item then
			ownedCount += 1
			slot.viewport.Visible = slot.model ~= nil
			slot.viewport.ImageColor3 = WHITE
			slot.viewport.ImageTransparency = 0
			slot.mystery.Visible = slot.model == nil
			slot.lockChip.Visible = false
			slot.nameLabel.Text = item.name
			slot.hintLabel.Text = item.blurb
			slot.frameGradient.Color = ColorSequence.new(WHITE, Color3.fromRGB(255, 236, 170))
			slot.frameStroke.Color = GOLD
			slot.frameStroke.Thickness = 4
			slot.equipButton.Visible = item.kind == "Pet" or item.kind == "Wear"
			if item.kind == "Wear" then
				local wearing = player:GetAttribute("Wearing_" .. item.id) ~= false
				slot.equipButton.Text = if wearing then "TAKE OFF" else "WEAR"
				setButtonStyle(slot.equipButton, if wearing then "white" else "green")
			elseif profile.equipped == item.id then
				slot.equipButton.Text = "UNEQUIP"
				setButtonStyle(slot.equipButton, "white")
			else
				slot.equipButton.Text = "EQUIP"
				setButtonStyle(slot.equipButton, "green")
			end
		else
			-- Locked: the item's shape in black if we know it, otherwise "?".
			slot.viewport.Visible = slot.model ~= nil
			slot.viewport.ImageColor3 = Color3.new(0, 0, 0)
			slot.viewport.ImageTransparency = 0.15
			slot.mystery.Visible = slot.model == nil
			slot.lockChip.Visible = true
			slot.nameLabel.Text = "???"
			slot.hintLabel.Text = "Find the code in a Blokko video"
			slot.frameGradient.Color = ColorSequence.new(WHITE, SKY)
			slot.frameStroke.Color = ROYAL
			slot.frameStroke.Thickness = 3
			slot.equipButton.Visible = false
		end
	end
	countChip.Text = string.format("%d / %d", ownedCount, Items.SLOT_COUNT)
end

for index, slot in slots do
	slot.equipButton.Activated:Connect(function()
		local item = Items.bySlot[index]
		if not item then
			return
		end
		if item.kind == "Wear" then
			local setWearing = remotes:FindFirstChild("SetWearing") :: RemoteEvent?
			if setWearing then
				local wearing = player:GetAttribute("Wearing_" .. item.id) ~= false
				setWearing:FireServer(item.id, not wearing)
			end
			return
		end
		if profile.equipped == item.id then
			setPetEquipped:FireServer(false)
		else
			setPetEquipped:FireServer(item.id)
		end
	end)
end

-- Worn items: the server flips "Wearing_<id>"; update the WEAR / TAKE OFF label.
player.AttributeChanged:Connect(function(name: string)
	if string.sub(name, 1, 8) == "Wearing_" then
		refreshCollection()
	end
end)

-- Spin the previews while the collection is open.
RunService.RenderStepped:Connect(function(dt)
	if currentPanel ~= collectionPanel then
		return
	end
	for _, slot in slots do
		if slot.model then
			slot.model:PivotTo(slot.model:GetPivot() * CFrame.Angles(0, dt * 1.2, 0))
		end
	end
end)

---------------------------------------------------------------------------
-- Pet toggle button
---------------------------------------------------------------------------

local function firstOwnedPet(): string?
	for _, item in Items.list do
		if item.kind == "Pet" and profile.owned[item.id] then
			return item.id
		end
	end
	return nil
end

local function refreshPetButton()
	local pet = firstOwnedPet()
	petButton.Visible = pet ~= nil
	if profile.equipped then
		petButton.Text = "PET: ON"
		setButtonStyle(petButton, "royal")
		petButton.BackgroundColor3 = Color3.fromRGB(120, 86, 200)
	else
		petButton.Text = "PET: OFF"
		setButtonStyle(petButton, "gray")
	end
end

petButton.Activated:Connect(function()
	if profile.equipped then
		setPetEquipped:FireServer(false)
	else
		local pet = firstOwnedPet()
		if pet then
			setPetEquipped:FireServer(pet)
		end
	end
end)

---------------------------------------------------------------------------
-- Profile updates
---------------------------------------------------------------------------

local function applyProfile(newProfile: any)
	if type(newProfile) ~= "table" then
		return
	end
	profile.owned = if type(newProfile.owned) == "table" then newProfile.owned else {}
	profile.equipped = if type(newProfile.equipped) == "string" then newProfile.equipped else nil
	profile.persistent = newProfile.persistent ~= false
	refreshCollection()
	refreshPetButton()
end

profileChanged.OnClientEvent:Connect(applyProfile)
task.spawn(function()
	local ok, initial = pcall(function()
		return getProfile:InvokeServer()
	end)
	if ok then
		applyProfile(initial)
	end
end)

---------------------------------------------------------------------------
-- Opening, closing and redeeming
---------------------------------------------------------------------------

local guideOnCodesOpened: (() -> ())? = nil

local function openCodes()
	openOnly(codePanel)
	setStatus("none", "")
	if guideOnCodesOpened then
		guideOnCodesOpened()
	end
	task.delay(0.3, function()
		if currentPanel == codePanel then
			codeBox:CaptureFocus()
		end
	end)
end

codesButton.Activated:Connect(function()
	if currentPanel == codePanel then
		openOnly(nil)
	else
		openCodes()
	end
end)
collectionButton.Activated:Connect(function()
	if currentPanel == collectionPanel then
		openOnly(nil)
	else
		refreshCollection()
		openOnly(collectionPanel)
	end
end)
code.close.Activated:Connect(function()
	openOnly(nil)
end)
collection.close.Activated:Connect(function()
	openOnly(nil)
end)

-- The kiosk in the plaza opens the code box too.
ProximityPromptService.PromptTriggered:Connect(function(prompt)
	if prompt.Name == "OpenCodes" then
		openCodes()
	end
end)

local busy = false
local function redeem()
	if busy then
		return
	end
	local typed = codeBox.Text
	if #typed == 0 then
		setStatus("error", "Type a code first!")
		shake(codeBox)
		return
	end
	busy = true
	redeemButton.Text = "CHECKING..."
	setStatus("busy", "Checking your code...")

	local ok, result = pcall(function()
		return redeemCode:InvokeServer(typed)
	end)

	busy = false
	redeemButton.Text = "REDEEM!"
	if not ok or type(result) ~= "table" then
		setStatus("error", "Couldn't reach the server. Try again!")
		shake(codeBox)
		return
	end
	local message = tostring(result.message)
	if result.ok then
		setStatus("ok", message)
		codeBox.Text = ""
		local itemId = if type(result.itemId) == "string" then result.itemId else nil
		task.delay(0.35, function()
			openOnly(nil)
			showReward(message, itemId)
		end)
	else
		setStatus("error", message)
		shake(codeBox)
	end
end

redeemButton.Activated:Connect(redeem)
codeBox.FocusLost:Connect(function(enterPressed)
	if enterPressed then
		redeem()
	end
end)

---------------------------------------------------------------------------
-- First-visit guide (3 steps)
--
-- There is no "seen the guide" field on the server, so this is remembered
-- for the session only, with an attribute on the local player.
---------------------------------------------------------------------------

local GUIDE_ATTRIBUTE = "HeroHQ_GuideSeen"
local GUIDE_SIZE = Vector2.new(420, 150)

local guide = Instance.new("Frame")
guide.Name = "Guide"
guide.AnchorPoint = Vector2.new(0.5, 1)
guide.Position = UDim2.new(0.5, 0, 1, 200)
guide.Size = UDim2.fromOffset(GUIDE_SIZE.X, GUIDE_SIZE.Y)
guide.BackgroundColor3 = WHITE
guide.Visible = false
guide.ZIndex = 15
guide.Parent = gui
corner(guide, 22)
stroke(guide, GOLD, 4)
gradient(guide, WHITE, SKY)
local GUIDE_SHOWN = UDim2.new(0.5, 0, 1, -96) -- sits just above the Glow bar
local GUIDE_HIDDEN = UDim2.new(0.5, 0, 1, 200)

local guideStep = bold(guide, {
	AnchorPoint = Vector2.new(0, 0.5),
	Position = UDim2.fromOffset(16, 0),
	Size = UDim2.fromOffset(70, 30),
	BackgroundTransparency = 0,
	BackgroundColor3 = ROYAL,
	Text = "1 / 3",
	ZIndex = 17,
})
corner(guideStep, 15)
stroke(guideStep, WHITE, 3)
local guideText = text(guide, {
	Position = UDim2.fromOffset(20, 20),
	Size = UDim2.new(1, -40, 0, 52),
	Text = "",
	TextWrapped = true,
	ZIndex = 16,
})
local guideSkip = button(guide, "SKIP", "white", UDim2.fromOffset(120, BUTTON_H), UDim2.new(0, 84, 1, -44))
guideSkip.ZIndex = 16
local guideNext = button(guide, "NEXT", "gold", UDim2.fromOffset(180, BUTTON_H), UDim2.new(1, -110, 1, -44))
guideNext.ZIndex = 16

-- A gold chevron that points at the thing the guide talks about.
local pointer = bold(gui, {
	Name = "GuidePointer",
	AnchorPoint = Vector2.new(0.5, 0.5),
	Size = UDim2.fromOffset(64, 64),
	Text = ">",
	TextColor3 = GOLD,
	TextStrokeTransparency = 0,
	Visible = false,
	ZIndex = 16,
})

local guideIndex = 0
local guideDone = false
local GUIDE_STEPS = {
	{ text = "Grab gold stars to power up!", next = "NEXT" },
	{ text = "Talk to the heroes for quests.", next = "NEXT" },
	{ text = "Got a secret code from a Blokko video? Enter it here!", next = "GOT IT!" },
}

local function nearestStar(from: Vector3): Vector3?
	local best, bestDistance = nil, math.huge
	for _, position in QuestSpots.stars do
		local distance = (position - from).Magnitude
		if distance < bestDistance then
			best, bestDistance = position, distance
		end
	end
	return best
end

local function nearestHero(from: Vector3): Vector3?
	local folder = workspace:FindFirstChild("HeroNPCs")
	if not folder then
		return nil
	end
	local best, bestDistance = nil, math.huge
	for _, model in folder:GetChildren() do
		local head = model:FindFirstChild("Head")
		if head and head:IsA("BasePart") then
			local distance = (head.Position - from).Magnitude
			if distance < bestDistance then
				best, bestDistance = head.Position + Vector3.new(0, 2.5, 0), distance
			end
		end
	end
	return best
end

local function finishGuide()
	if guideDone then
		return
	end
	guideDone = true
	guideIndex = 0
	player:SetAttribute(GUIDE_ATTRIBUTE, true)
	pointer.Visible = false
	codesDot.Visible = false
	guideOnCodesOpened = nil
	local t = tween(guide, 0.3, { Position = GUIDE_HIDDEN }, Enum.EasingStyle.Quad, Enum.EasingDirection.In)
	t.Completed:Connect(function()
		guide.Visible = false
	end)
end

local function showGuideStep(index: number)
	if guideDone then
		return
	end
	if index > #GUIDE_STEPS then
		finishGuide()
		return
	end
	guideIndex = index
	local step = GUIDE_STEPS[index]
	guideStep.Text = string.format("%d / %d", index, #GUIDE_STEPS)
	guideText.Text = step.text
	guideNext.Text = step.next
	codesDot.Visible = index == 3
	-- Bounce the card for each new step.
	guide.Position = GUIDE_SHOWN + UDim2.fromOffset(0, 24)
	tween(guide, 0.35, { Position = GUIDE_SHOWN }, Enum.EasingStyle.Back)
end

local function startGuide()
	if guideDone or player:GetAttribute(GUIDE_ATTRIBUTE) == true then
		guideDone = true
		return
	end
	guide.Visible = true
	guide.Position = GUIDE_HIDDEN
	showGuideStep(1)
end

guideNext.Activated:Connect(function()
	showGuideStep(guideIndex + 1)
end)
guideSkip.Activated:Connect(finishGuide)
guideOnCodesOpened = function()
	if guideIndex == 3 then
		finishGuide()
	end
end

-- Places the chevron at a world point (or at the screen edge, pointing toward it).
local function pointAtWorld(target: Vector3)
	local camera = workspace.CurrentCamera
	if not camera then
		pointer.Visible = false
		return
	end
	local screen, _ = camera:WorldToScreenPoint(target)
	local scale = uiScale.Scale
	local p = Vector2.new(screen.X, screen.Y) / scale
	local centre = canvas / 2
	local margin = 70
	local onScreen = screen.Z > 0
		and p.X > margin
		and p.X < canvas.X - margin
		and p.Y > margin
		and p.Y < canvas.Y - margin
	local bob = math.sin(os.clock() * 6) * 8
	pointer.Visible = true
	if onScreen then
		-- Point down at it, bobbing just above.
		pointer.Rotation = 90
		pointer.Position = UDim2.fromOffset(p.X, p.Y - 46 + bob)
	else
		local dir = p - centre
		if screen.Z <= 0 then
			dir = -dir
		end
		if dir.Magnitude < 1 then
			dir = Vector2.new(0, 1)
		end
		dir = dir.Unit
		local half = centre - Vector2.new(margin, margin)
		local t = math.min(
			if math.abs(dir.X) > 1e-3 then half.X / math.abs(dir.X) else math.huge,
			if math.abs(dir.Y) > 1e-3 then half.Y / math.abs(dir.Y) else math.huge
		)
		local edge = centre + dir * (t + bob)
		pointer.Rotation = math.deg(math.atan2(dir.Y, dir.X))
		pointer.Position = UDim2.fromOffset(edge.X, edge.Y)
	end
end

local lastTargetCheck = 0
local guideTarget: Vector3? = nil
RunService.RenderStepped:Connect(function()
	if guideDone or guideIndex == 0 then
		return
	end
	if filming() or popupOpen or currentPanel ~= nil then
		pointer.Visible = false
		guide.Visible = false
		return
	end
	guide.Visible = true
	if guideIndex == 3 then
		-- Point left at the CODES button.
		local abs = codesButton.AbsolutePosition + codesButton.AbsoluteSize * Vector2.new(1, 0.5)
		local p = abs / uiScale.Scale
		pointer.Visible = true
		pointer.Rotation = 180
		pointer.Position = UDim2.fromOffset(p.X + 40 + math.sin(os.clock() * 6) * 8, p.Y)
		codesDot.Size = UDim2.fromOffset(20 + math.sin(os.clock() * 6) * 3, 20 + math.sin(os.clock() * 6) * 3)
		return
	end
	local now = os.clock()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	if not (root and root:IsA("BasePart")) then
		pointer.Visible = false
		return
	end
	if now - lastTargetCheck > 0.5 then
		lastTargetCheck = now
		guideTarget = if guideIndex == 1 then nearestStar(root.Position) else nearestHero(root.Position)
	end
	if guideTarget then
		pointAtWorld(guideTarget)
	else
		pointer.Visible = false
	end
end)

-- Moving on by doing: a Cheer Star finishes step 1, a hero's quest card step 2.
task.spawn(function()
	local folder = remotes:WaitForChild("GlowQuests", 60)
	local glowEvent = folder and folder:WaitForChild("GlowEvent", 10)
	if not (glowEvent and glowEvent:IsA("RemoteEvent")) then
		return
	end
	glowEvent.OnClientEvent:Connect(function(name: any, payload: any)
		if guideDone then
			return
		end
		if guideIndex == 1 and name == "gain" and type(payload) == "table" and payload.reason == "Cheer Star" then
			task.delay(0.8, function()
				if guideIndex == 1 then
					showGuideStep(2)
				end
			end)
		elseif guideIndex == 2 and name == "card" then
			task.delay(0.8, function()
				if guideIndex == 2 then
					showGuideStep(3)
				end
			end)
		end
	end)
end)

---------------------------------------------------------------------------
-- Start
---------------------------------------------------------------------------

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

refreshCollection()
refreshPetButton()

task.spawn(function()
	if not player.Character then
		player.CharacterAdded:Wait()
	end
	task.wait(3)
	startGuide()
end)
