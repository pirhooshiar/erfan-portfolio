--[[
	CityRP (client)
	---------------
	Little feel-good effects for Hero Street. The server tells this player
	(Remotes.CityRPFx) when something happened to them; nothing is sent back.

	  "checkup" - a friendly "All better! ♥" floats up over your head with a
	              short sparkle (Hero Clinic beds). No injuries, just smiles.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer

local remotes = ReplicatedStorage:WaitForChild("Remotes", 30)
local fx = remotes and remotes:WaitForChild("CityRPFx", 30)
if not (fx and fx:IsA("RemoteEvent")) then
	return
end

local busy = false

local function allBetter()
	local character = player.Character
	local head = character and character:FindFirstChild("Head")
	if busy or not (head and head:IsA("BasePart")) then
		return
	end
	busy = true

	local gui = Instance.new("BillboardGui")
	gui.Name = "AllBetter"
	gui.Size = UDim2.fromOffset(220, 60)
	gui.StudsOffset = Vector3.new(0, 2.5, 0)
	gui.AlwaysOnTop = true
	gui.LightInfluence = 0
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.Text = "All better! ♥"
	label.TextColor3 = Color3.fromRGB(255, 120, 170)
	label.TextStrokeTransparency = 0.2
	label.TextStrokeColor3 = Color3.new(1, 1, 1)
	label.Parent = gui
	gui.Parent = head

	local attach = Instance.new("Attachment")
	attach.Name = "AllBetterSparkle"
	attach.Parent = head
	local sparkle = Instance.new("ParticleEmitter")
	sparkle.Color = ColorSequence.new(Color3.fromRGB(255, 190, 220), Color3.fromRGB(255, 240, 150))
	sparkle.LightEmission = 0.6
	sparkle.Size = NumberSequence.new(0.35, 0)
	sparkle.Lifetime = NumberRange.new(0.6, 1)
	sparkle.Speed = NumberRange.new(3, 5)
	sparkle.SpreadAngle = Vector2.new(180, 180)
	sparkle.Rate = 0
	sparkle.Parent = attach
	sparkle:Emit(24)

	local info = TweenInfo.new(2, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	TweenService:Create(gui, info, { StudsOffset = Vector3.new(0, 5, 0) }):Play()
	TweenService:Create(label, info, { TextTransparency = 1, TextStrokeTransparency = 1 }):Play()
	task.delay(2.2, function()
		gui:Destroy()
		attach:Destroy()
		busy = false
	end)
end

fx.OnClientEvent:Connect(function(kind: unknown)
	if kind == "checkup" then
		allBetter()
	end
end)
