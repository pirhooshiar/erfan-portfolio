--[[
	HUD
	---
	The player's on-screen buttons and panels:
	  * CODES       - the secret-code box (also opens from the kiosk in the plaza)
	  * COLLECTION  - 4 slots: Gloom's Shadow Bat plus 3 locked "???" for future episodes
	  * PET ON/OFF  - shows once you own a pet

	The client never decides anything important: it sends the typed code to
	the server and shows whatever the server answers.
]]

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Items = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Items"))
local PetModels = require(ReplicatedStorage.Shared:WaitForChild("PetModels"))

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local redeemCode = remotes:WaitForChild("RedeemCode") :: RemoteFunction
local getProfile = remotes:WaitForChild("GetProfile") :: RemoteFunction
local profileChanged = remotes:WaitForChild("ProfileChanged") :: RemoteEvent
local setPetEquipped = remotes:WaitForChild("SetPetEquipped") :: RemoteEvent

-- Colours and fonts (match the world's palette).
local GOLD = Color3.fromRGB(255, 196, 46)
local ROYAL = Color3.fromRGB(45, 110, 220)
local DARK = Color3.fromRGB(32, 34, 46)
local WHITE = Color3.fromRGB(255, 255, 255)
local GREEN = Color3.fromRGB(70, 200, 110)
local RED = Color3.fromRGB(235, 80, 80)
local FONT = Enum.Font.FredokaOne

local profile = { owned = {} :: { [string]: boolean }, equipped = nil :: string?, persistent = true }

---------------------------------------------------------------------------
-- UI helpers
---------------------------------------------------------------------------

local function corner(parent: Instance, radius: number?)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius or 12)
	c.Parent = parent
end

local function stroke(parent: Instance, color: Color3, thickness: number?)
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Thickness = thickness or 3
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = parent
end

local function text(parent: Instance, props: { [string]: any }): TextLabel
	local label = Instance.new("TextLabel")
	label.BackgroundTransparency = 1
	label.Font = FONT
	label.TextScaled = true
	label.TextColor3 = WHITE
	for key, value in props do
		(label :: any)[key] = value
	end
	label.Parent = parent
	return label
end

local function button(parent: Instance, label: string, color: Color3, size: UDim2): TextButton
	local b = Instance.new("TextButton")
	b.Size = size
	b.BackgroundColor3 = color
	b.AutoButtonColor = true
	b.Font = FONT
	b.TextScaled = true
	b.TextColor3 = WHITE
	b.Text = label
	b.Parent = parent
	corner(b, 12)
	stroke(b, DARK, 3)
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0.15, 0)
	pad.PaddingBottom = UDim.new(0.15, 0)
	pad.PaddingLeft = UDim.new(0.08, 0)
	pad.PaddingRight = UDim.new(0.08, 0)
	pad.Parent = b
	return b
end

local function panel(parent: Instance, name: string, size: UDim2): Frame
	local f = Instance.new("Frame")
	f.Name = name
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(0.5, 0.5)
	f.Size = size
	f.BackgroundColor3 = Color3.fromRGB(250, 248, 240)
	f.Visible = false
	f.Parent = parent
	corner(f, 18)
	stroke(f, DARK, 4)
	return f
end

---------------------------------------------------------------------------
-- Screen setup
---------------------------------------------------------------------------

local gui = Instance.new("ScreenGui")
gui.Name = "HeroHQ_HUD"
gui.ResetOnSpawn = false
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling
gui.Parent = player:WaitForChild("PlayerGui")

-- Scale everything a little down on small (phone) screens.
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

-- Left-side button column.
local column = Instance.new("Frame")
column.Name = "Buttons"
column.AnchorPoint = Vector2.new(0, 0.5)
column.Position = UDim2.new(0, 14, 0.5, 0)
column.Size = UDim2.fromOffset(170, 190)
column.BackgroundTransparency = 1
column.Parent = gui
local list = Instance.new("UIListLayout")
list.Padding = UDim.new(0, 10)
list.SortOrder = Enum.SortOrder.LayoutOrder
list.Parent = column

local codesButton = button(column, "CODES", GOLD, UDim2.fromOffset(170, 54))
codesButton.LayoutOrder = 1
local collectionButton = button(column, "COLLECTION", ROYAL, UDim2.fromOffset(170, 54))
collectionButton.LayoutOrder = 2
local petButton = button(column, "PET: ON", Color3.fromRGB(110, 80, 160), UDim2.fromOffset(170, 54))
petButton.LayoutOrder = 3
petButton.Visible = false

---------------------------------------------------------------------------
-- Toast + confetti
---------------------------------------------------------------------------

local toast = text(gui, {
	Name = "Toast",
	AnchorPoint = Vector2.new(0.5, 0),
	Position = UDim2.new(0.5, 0, 0, -80),
	Size = UDim2.fromOffset(520, 64),
	BackgroundTransparency = 0,
	BackgroundColor3 = GOLD,
	TextColor3 = DARK,
	Text = "",
	Visible = false,
})
corner(toast, 16)
stroke(toast, DARK, 4)

local toastToken = 0
local function showToast(message: string)
	toastToken += 1
	local myToken = toastToken
	toast.Text = message
	toast.Visible = true
	toast.Position = UDim2.new(0.5, 0, 0, -80)
	TweenService:Create(toast, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Position = UDim2.new(0.5, 0, 0, 24) })
		:Play()
	task.delay(3.5, function()
		if toastToken == myToken then
			local out = TweenService:Create(toast, TweenInfo.new(0.3), { Position = UDim2.new(0.5, 0, 0, -80) })
			out:Play()
			out.Completed:Wait()
			if toastToken == myToken then
				toast.Visible = false
			end
		end
	end)
end

local confettiColors = { GOLD, ROYAL, RED, GREEN, WHITE, Color3.fromRGB(190, 110, 230) }
local function confetti()
	for _ = 1, 40 do
		local bit = Instance.new("Frame")
		bit.Size = UDim2.fromOffset(math.random(8, 14), math.random(12, 20))
		bit.Position = UDim2.new(math.random(), 0, 0, -30)
		bit.BackgroundColor3 = confettiColors[math.random(1, #confettiColors)]
		bit.BorderSizePixel = 0
		bit.Rotation = math.random(0, 360)
		bit.Parent = gui
		local fall = TweenService:Create(
			bit,
			TweenInfo.new(1.6 + math.random() * 1.2, Enum.EasingStyle.Quad, Enum.EasingDirection.In),
			{
				Position = UDim2.new(bit.Position.X.Scale + (math.random() - 0.5) * 0.2, 0, 1.1, 0),
				Rotation = bit.Rotation + math.random(-360, 360),
			}
		)
		fall:Play()
		fall.Completed:Connect(function()
			bit:Destroy()
		end)
	end
end

---------------------------------------------------------------------------
-- Code panel
---------------------------------------------------------------------------

local codePanel = panel(gui, "CodePanel", UDim2.fromOffset(420, 270))
text(codePanel, {
	Position = UDim2.new(0, 20, 0, 14),
	Size = UDim2.new(1, -80, 0, 44),
	Text = "SECRET CODE",
	TextColor3 = DARK,
	TextXAlignment = Enum.TextXAlignment.Left,
})
text(codePanel, {
	Position = UDim2.new(0, 20, 0, 60),
	Size = UDim2.new(1, -40, 0, 26),
	Text = "Find it at the end of Blokko's videos!",
	TextColor3 = Color3.fromRGB(90, 90, 110),
	TextXAlignment = Enum.TextXAlignment.Left,
})
local codeCloseButton = button(codePanel, "X", RED, UDim2.fromOffset(44, 44))
codeCloseButton.Position = UDim2.new(1, -58, 0, 14)

local codeBox = Instance.new("TextBox")
codeBox.Name = "CodeBox"
codeBox.Position = UDim2.new(0, 20, 0, 100)
codeBox.Size = UDim2.new(1, -40, 0, 56)
codeBox.BackgroundColor3 = WHITE
codeBox.ClearTextOnFocus = false
codeBox.Font = FONT
codeBox.PlaceholderText = "TYPE CODE HERE"
codeBox.PlaceholderColor3 = Color3.fromRGB(170, 170, 185)
codeBox.Text = ""
codeBox.TextColor3 = DARK
codeBox.TextScaled = true
codeBox.Parent = codePanel
corner(codeBox, 12)
stroke(codeBox, ROYAL, 3)

local redeemButton = button(codePanel, "REDEEM", GREEN, UDim2.new(1, -40, 0, 50))
redeemButton.Position = UDim2.new(0, 20, 0, 166)

local statusLabel = text(codePanel, {
	Position = UDim2.new(0, 20, 0, 222),
	Size = UDim2.new(1, -40, 0, 34),
	Text = "",
	TextColor3 = DARK,
	TextWrapped = true,
})

-- Keep the box short and letters/numbers only (the server checks again).
codeBox:GetPropertyChangedSignal("Text"):Connect(function()
	local cleaned = string.sub(string.upper((string.gsub(codeBox.Text, "[^%w]", ""))), 1, 20)
	if cleaned ~= codeBox.Text then
		codeBox.Text = cleaned
	end
end)

---------------------------------------------------------------------------
-- Collection panel
---------------------------------------------------------------------------

local collectionPanel = panel(gui, "CollectionPanel", UDim2.fromOffset(560, 330))
text(collectionPanel, {
	Position = UDim2.new(0, 20, 0, 14),
	Size = UDim2.new(1, -80, 0, 44),
	Text = "COLLECTION",
	TextColor3 = DARK,
	TextXAlignment = Enum.TextXAlignment.Left,
})
local countLabel = text(collectionPanel, {
	Position = UDim2.new(0, 20, 0, 60),
	Size = UDim2.new(1, -40, 0, 26),
	Text = "0 / 4 collected",
	TextColor3 = Color3.fromRGB(90, 90, 110),
	TextXAlignment = Enum.TextXAlignment.Left,
})
local collectionCloseButton = button(collectionPanel, "X", RED, UDim2.fromOffset(44, 44))
collectionCloseButton.Position = UDim2.new(1, -58, 0, 14)

local grid = Instance.new("Frame")
grid.Position = UDim2.new(0, 20, 0, 100)
grid.Size = UDim2.new(1, -40, 1, -116)
grid.BackgroundTransparency = 1
grid.Parent = collectionPanel
local gridLayout = Instance.new("UIGridLayout")
gridLayout.CellSize = UDim2.fromOffset(120, 210)
gridLayout.CellPadding = UDim2.fromOffset(10, 10)
gridLayout.HorizontalAlignment = Enum.HorizontalAlignment.Center
gridLayout.SortOrder = Enum.SortOrder.LayoutOrder
gridLayout.Parent = grid

type Slot = {
	frame: Frame,
	viewport: ViewportFrame,
	lockLabel: TextLabel,
	nameLabel: TextLabel,
	equipButton: TextButton,
	model: Model?,
}
local slots: { Slot } = {}

for index = 1, Items.SLOT_COUNT do
	local frame = Instance.new("Frame")
	frame.LayoutOrder = index
	frame.BackgroundColor3 = Color3.fromRGB(226, 232, 245)
	frame.Parent = grid
	corner(frame, 14)
	stroke(frame, DARK, 3)

	local viewport = Instance.new("ViewportFrame")
	viewport.Position = UDim2.new(0, 8, 0, 8)
	viewport.Size = UDim2.new(1, -16, 0, 104)
	viewport.BackgroundColor3 = Color3.fromRGB(40, 44, 70)
	viewport.Ambient = Color3.fromRGB(180, 180, 200)
	viewport.LightColor = Color3.fromRGB(255, 240, 210)
	viewport.Visible = false
	viewport.Parent = frame
	corner(viewport, 10)

	local lockLabel = text(frame, {
		Position = UDim2.new(0, 8, 0, 8),
		Size = UDim2.new(1, -16, 0, 104),
		BackgroundTransparency = 0,
		BackgroundColor3 = Color3.fromRGB(70, 74, 96),
		Text = "???",
		TextColor3 = Color3.fromRGB(200, 200, 215),
	})
	corner(lockLabel, 10)

	local nameLabel = text(frame, {
		Position = UDim2.new(0, 6, 0, 118),
		Size = UDim2.new(1, -12, 0, 40),
		Text = "Locked",
		TextColor3 = DARK,
		TextWrapped = true,
	})

	local equipButton = button(frame, "EQUIP", GREEN, UDim2.new(1, -16, 0, 36))
	equipButton.Position = UDim2.new(0, 8, 1, -44)
	equipButton.Visible = false

	slots[index] = {
		frame = frame,
		viewport = viewport,
		lockLabel = lockLabel,
		nameLabel = nameLabel,
		equipButton = equipButton,
		model = nil,
	}
end

-- Shows a spinning 3D preview of a pet in a slot.
local function setPreview(slot: Slot, itemId: string)
	if slot.model then
		return
	end
	local preview = PetModels.build(itemId, { anchored = true })
	if not preview then
		return
	end
	preview:PivotTo(CFrame.new())
	preview.Parent = slot.viewport
	local camera = Instance.new("Camera")
	camera.FieldOfView = 40
	-- Frame the whole pet, whatever its size (part pet ~1.5 studs, mesh pet ~2).
	local fit = math.max(preview:GetExtentsSize().Magnitude / 1.9, 1)
	camera.CFrame = CFrame.lookAt(Vector3.new(1.2, 0.8, -3.6) * fit, Vector3.new(0, 0.1, 0))
	camera.Parent = slot.viewport
	slot.viewport.CurrentCamera = camera
	slot.model = preview
end

local function refreshCollection()
	local ownedCount = 0
	for index, slot in slots do
		local item = Items.bySlot[index]
		local owned = item ~= nil and profile.owned[item.id] == true
		if owned and item then
			ownedCount += 1
			setPreview(slot, item.id)
			slot.viewport.Visible = true
			slot.lockLabel.Visible = false
			slot.nameLabel.Text = item.name
			slot.equipButton.Visible = item.kind == "Pet"
			if profile.equipped == item.id then
				slot.equipButton.Text = "UNEQUIP"
				slot.equipButton.BackgroundColor3 = RED
			else
				slot.equipButton.Text = "EQUIP"
				slot.equipButton.BackgroundColor3 = GREEN
			end
		else
			slot.viewport.Visible = false
			slot.lockLabel.Visible = true
			slot.nameLabel.Text = "Locked"
			slot.equipButton.Visible = false
		end
	end
	countLabel.Text = string.format("%d / %d collected", ownedCount, Items.SLOT_COUNT)
end

for index, slot in slots do
	slot.equipButton.Activated:Connect(function()
		local item = Items.bySlot[index]
		if not item then
			return
		end
		if profile.equipped == item.id then
			setPetEquipped:FireServer(false)
		else
			setPetEquipped:FireServer(item.id)
		end
	end)
end

-- Spin the previews while the collection is open.
RunService.RenderStepped:Connect(function(dt)
	if not collectionPanel.Visible then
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
		petButton.BackgroundColor3 = Color3.fromRGB(110, 80, 160)
	else
		petButton.Text = "PET: OFF"
		petButton.BackgroundColor3 = Color3.fromRGB(120, 120, 135)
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

local function openOnly(target: Frame?)
	codePanel.Visible = target == codePanel
	collectionPanel.Visible = target == collectionPanel
end

local function openCodes()
	openOnly(codePanel)
	statusLabel.Text = ""
	codeBox:CaptureFocus()
end

codesButton.Activated:Connect(function()
	if codePanel.Visible then
		openOnly(nil)
	else
		openCodes()
	end
end)
collectionButton.Activated:Connect(function()
	if collectionPanel.Visible then
		openOnly(nil)
	else
		refreshCollection()
		openOnly(collectionPanel)
	end
end)
codeCloseButton.Activated:Connect(function()
	openOnly(nil)
end)
collectionCloseButton.Activated:Connect(function()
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
	local code = codeBox.Text
	if #code == 0 then
		statusLabel.TextColor3 = RED
		statusLabel.Text = "Type a code first!"
		return
	end
	busy = true
	redeemButton.Text = "CHECKING..."
	statusLabel.TextColor3 = DARK
	statusLabel.Text = ""

	local ok, result = pcall(function()
		return redeemCode:InvokeServer(code)
	end)

	busy = false
	redeemButton.Text = "REDEEM"
	if not ok or type(result) ~= "table" then
		statusLabel.TextColor3 = RED
		statusLabel.Text = "Couldn't reach the server. Try again!"
		return
	end
	statusLabel.TextColor3 = if result.ok then GREEN else RED
	statusLabel.Text = tostring(result.message)
	if result.ok then
		codeBox.Text = ""
		showToast(tostring(result.message))
		confetti()
	end
end

redeemButton.Activated:Connect(redeem)
codeBox.FocusLost:Connect(function(enterPressed)
	if enterPressed then
		redeem()
	end
end)

refreshCollection()
refreshPetButton()
