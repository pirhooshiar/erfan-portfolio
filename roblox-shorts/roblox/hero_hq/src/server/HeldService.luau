--[[
	HeldService
	-----------
	Gives every owned "Held" item (Items.luau, kind = "Held") to the player as
	a Tool in their Backpack, after their save loads and after every respawn.
	Kids equip it from the normal Roblox hotbar.

	Clicking/tapping while holding it does a little "cheer": a burst of gold
	sparkles from the tip (rate limited, purely cosmetic, no rewards).

	Main.server.luau calls HeldService.init() after DataService.init().
	CodeService calls HeldService.give(player, itemId) right after a code grants one.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Items = require(ReplicatedStorage.Shared.Items)
local HeldModels = require(ReplicatedStorage.Shared.HeldModels)
local DataService = require(script.Parent.DataService)

local HeldService = {}

local CHEER_GAP = 1.0
local lastCheer: { [Player]: number } = {}

local function hasTool(player: Player, itemId: string): boolean
	for _, container in { player:FindFirstChildOfClass("Backpack"), player.Character } do
		if container then
			for _, t in container:GetChildren() do
				if t:IsA("Tool") and t:GetAttribute("HeldItem") == itemId then
					return true
				end
			end
		end
	end
	return false
end

local function cheer(player: Player, tool: Tool)
	local now = os.clock()
	if lastCheer[player] and now - lastCheer[player] < CHEER_GAP then
		return
	end
	lastCheer[player] = now
	local tip = tool:FindFirstChild("FingerTip", true) or tool:FindFirstChild("Handle")
	if not tip or not tip:IsA("BasePart") then
		return
	end
	local burst = tip:FindFirstChild("CheerSparkles") :: ParticleEmitter?
	if not burst then
		local e = Instance.new("ParticleEmitter")
		e.Name = "CheerSparkles"
		e.Enabled = false
		e.Color = ColorSequence.new(Color3.fromRGB(255, 214, 90), Color3.fromRGB(255, 255, 255))
		e.LightEmission = 0.8
		e.Size = NumberSequence.new({ NumberSequenceKeypoint.new(0, 0.35), NumberSequenceKeypoint.new(1, 0) })
		e.Lifetime = NumberRange.new(0.5, 0.9)
		e.Speed = NumberRange.new(6, 10)
		e.SpreadAngle = Vector2.new(60, 60)
		e.Rate = 0
		e.Parent = tip
		burst = e
	end
	(burst :: ParticleEmitter):Emit(18)
end

local function makeTool(item: Items.Item): Tool?
	local model = HeldModels.build(item.id)
	if not model then
		return nil
	end
	local tool = Instance.new("Tool")
	tool.Name = item.name
	tool.ToolTip = item.blurb
	tool.CanBeDropped = false
	tool.RequiresHandle = true
	tool:SetAttribute("HeldItem", item.id)
	-- Hold it upright, a little in front of the fist.
	tool.Grip = CFrame.new(0, 0, 0)
	for _, child in model:GetChildren() do
		child.Parent = tool
	end
	model:Destroy()
	tool.Activated:Connect(function()
		local owner = Players:GetPlayerFromCharacter(tool.Parent)
		if owner then
			cheer(owner, tool)
		end
	end)
	return tool
end

-- Puts the item's Tool in the player's Backpack (once) if they own it.
function HeldService.give(player: Player, itemId: string)
	local item = Items.byId[itemId]
	if not item or item.kind ~= "Held" or not DataService.owns(player, itemId) then
		return
	end
	if hasTool(player, itemId) then
		return
	end
	local backpack = player:FindFirstChildOfClass("Backpack")
	if not backpack then
		return
	end
	local tool = makeTool(item)
	if tool then
		tool.Parent = backpack
	end
end

local function giveAll(player: Player)
	for _, item in Items.list do
		if item.kind == "Held" then
			HeldService.give(player, item.id)
		end
	end
end

function HeldService.init()
	DataService.onLoaded(function(player: Player)
		giveAll(player)
	end)
	local function hook(player: Player)
		player.CharacterAdded:Connect(function()
			-- The Backpack is rebuilt on respawn; give the items back.
			player:WaitForChild("Backpack", 10)
			task.wait(0.2)
			if player.Parent == Players and DataService.get(player) then
				giveAll(player)
			end
		end)
	end
	for _, player in Players:GetPlayers() do
		hook(player)
	end
	Players.PlayerAdded:Connect(hook)
	Players.PlayerRemoving:Connect(function(player)
		lastCheer[player] = nil
	end)
end

return HeldService
