--[[
	HeldService
	-----------
	Gives every owned "Held" item (Items.luau, kind = "Held") to the player as
	a Tool in their Backpack, after their save loads and after every respawn.
	Kids equip it from the normal Roblox hotbar.

	Clicking/tapping while holding it does a little "cheer": a burst of gold
	sparkles from the tip (rate limited, purely cosmetic, no rewards).

	Worn items (kind = "Wear", e.g. Benji's Puffy Jacket) are welded onto the
	body on every spawn while the player has them switched on (default on).
	The Collection's WEAR / TAKE OFF button fires Remotes.SetWearing(id, on);
	the choice lasts for the session and shows as a player attribute
	"Wearing_<id>" (true/false) that the HUD reads.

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

---------------------------------------------------------------------------
-- Worn items
---------------------------------------------------------------------------

local function bodyPart(character: Model, names: { string }): BasePart?
	for _, name in names do
		local p = character:FindFirstChild(name)
		if p and p:IsA("BasePart") then
			return p
		end
	end
	return nil
end

-- Moves `piece` onto `anchor` (centred, same facing) and welds every part to it.
local function weldOnto(piece: Model, anchor: BasePart, into: Model)
	piece:PivotTo(anchor.CFrame)
	for _, d in piece:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = false
			local weld = Instance.new("WeldConstraint")
			weld.Part0 = anchor
			weld.Part1 = d
			weld.Parent = d
		end
	end
	for _, child in piece:GetChildren() do
		child.Parent = into
	end
	piece:Destroy()
end

local function takeOff(player: Player, itemId: string)
	local character = player.Character
	local worn = character and character:FindFirstChild("Wear_" .. itemId)
	if worn then
		worn:Destroy()
	end
end

local function putOn(player: Player, itemId: string)
	local spec = HeldModels.wearBuilders[itemId]
	local character = player.Character
	if not spec or not character or character:FindFirstChild("Wear_" .. itemId) then
		return
	end
	local torso = bodyPart(character, { "UpperTorso", "Torso" })
	if not torso then
		return
	end
	local holder = Instance.new("Model")
	holder.Name = "Wear_" .. itemId
	weldOnto(spec.body(torso.Size), torso, holder)
	if spec.sleeve then
		for _, names in { { "RightUpperArm", "Right Arm" }, { "LeftUpperArm", "Left Arm" } } do
			local arm = bodyPart(character, names)
			if arm then
				weldOnto(spec.sleeve(arm.Size), arm, holder)
			end
		end
	end
	holder.Parent = character
end

local function wantsWorn(player: Player, itemId: string): boolean
	return player:GetAttribute("Wearing_" .. itemId) ~= false
end

-- Switches a worn item on (if owned) and shows it right away.
function HeldService.wear(player: Player, itemId: string, on: boolean)
	local item = Items.byId[itemId]
	if not item or item.kind ~= "Wear" or not DataService.owns(player, itemId) then
		return
	end
	player:SetAttribute("Wearing_" .. itemId, on)
	if on then
		putOn(player, itemId)
	else
		takeOff(player, itemId)
	end
end

local function giveAll(player: Player)
	for _, item in Items.list do
		if item.kind == "Held" then
			HeldService.give(player, item.id)
		elseif item.kind == "Wear" and DataService.owns(player, item.id) then
			if player:GetAttribute("Wearing_" .. item.id) == nil then
				player:SetAttribute("Wearing_" .. item.id, true)
			end
			if wantsWorn(player, item.id) then
				putOn(player, item.id)
			end
		end
	end
end

local wearLimiter: { [Player]: number } = {}

function HeldService.init()
	local remotes = ReplicatedStorage:WaitForChild("Remotes")
	local setWearing = remotes:FindFirstChild("SetWearing") :: RemoteEvent?
	if not setWearing then
		local r = Instance.new("RemoteEvent")
		r.Name = "SetWearing"
		r.Parent = remotes
		setWearing = r
	end
	(setWearing :: RemoteEvent).OnServerEvent:Connect(function(player: Player, itemId: any, on: any)
		local now = os.clock()
		if wearLimiter[player] and now - wearLimiter[player] < 0.5 then
			return
		end
		wearLimiter[player] = now
		if type(itemId) == "string" and #itemId <= 40 and type(on) == "boolean" then
			HeldService.wear(player, itemId, on)
		end
	end)

	DataService.onLoaded(function(player: Player)
		giveAll(player)
	end)
	local function hook(player: Player)
		player.CharacterAdded:Connect(function()
			-- The Backpack is rebuilt on respawn; give the items back.
			player:WaitForChild("Backpack", 10)
			if player.Character then
				player.Character:WaitForChild("HumanoidRootPart", 10)
			end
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
		wearLimiter[player] = nil
	end)
end

return HeldService
