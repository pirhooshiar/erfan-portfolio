--[[
	PetService
	----------
	Spawns the pet that follows a player around.

	How the follow works (smooth, no physics jitter):
	  * The pet is an unanchored, non-colliding, very light model.
	  * An Attachment "HeroHQ_PetTarget" is added to the player's HumanoidRootPart,
	    a little behind and above their right shoulder.
	  * AlignPosition + AlignOrientation pull the pet to that attachment.
	  * The pet's network owner is the player, so the physics runs on their own
	    device and the motion is buttery smooth for them; others see it replicated.
	  * The player's client (PetClient) bobs the target attachment up and down.

	Glow: when the player jumps, their client fires PetJumped. The server then
	tints the pet gold and turns its light up for a moment, so everyone sees it.

	Glow levels (Glow Quests): the pet also shows its owner's Glow level all the
	time (PetModels.applyGlowLevel). GlowService calls PetService.refreshGlow
	when the level changes.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Glow = require(ReplicatedStorage.Shared.Glow)
local Items = require(ReplicatedStorage.Shared.Items)
local PetModels = require(ReplicatedStorage.Shared.PetModels)
local DataService = require(script.Parent.DataService)
local RateLimiter = require(script.Parent.RateLimiter)

local PetService = {}

local TARGET_NAME = "HeroHQ_PetTarget"
local TARGET_OFFSET = Vector3.new(2.4, 1.6, 2.2) -- right, up, behind
local GLOW_COOLDOWN = 0.35
local SNAP_DISTANCE = 80 -- teleport the pet if it ever falls this far behind

local petsFolder: Folder
local activePets: { [Player]: Model } = {}
local lastGlow: { [Player]: number } = {}
local equipLimiter = RateLimiter.new(10, 30, 0.5)
local jumpLimiter = RateLimiter.new(120, 60, 0.2)

local function getRoot(player: Player): BasePart?
	local character = player.Character
	if not character then
		return nil
	end
	return character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

function PetService.despawn(player: Player)
	local model = activePets[player]
	if model then
		model:Destroy()
		activePets[player] = nil
	end
	local root = getRoot(player)
	local target = root and root:FindFirstChild(TARGET_NAME)
	if target then
		target:Destroy()
	end
end

local function glowLevelFor(player: Player): number
	local data = DataService.get(player)
	return if data then Glow.levelFor(data.glow) else 1
end

-- Re-applies the Glow level look to the player's pet (if it is out).
function PetService.refreshGlow(player: Player)
	local model = activePets[player]
	if model and model.Parent then
		PetModels.applyGlowLevel(model, glowLevelFor(player))
	end
end

-- Builds the pet and attaches it to the player's current character.
function PetService.spawn(player: Player, itemId: string)
	PetService.despawn(player)

	local item = Items.byId[itemId]
	if not item or item.kind ~= "Pet" then
		return
	end
	local root = getRoot(player)
	if not root then
		return
	end
	local model = PetModels.build(itemId, { anchored = false })
	if not model or not model.PrimaryPart then
		return
	end
	local body = model.PrimaryPart :: BasePart

	local target = Instance.new("Attachment")
	target.Name = TARGET_NAME
	target.Position = TARGET_OFFSET
	target:SetAttribute("BasePosition", TARGET_OFFSET)
	target.Parent = root

	model:PivotTo(root.CFrame * CFrame.new(TARGET_OFFSET))

	local petAlign = body:FindFirstChild("PetAlign") :: Attachment

	local alignPosition = Instance.new("AlignPosition")
	alignPosition.Mode = Enum.PositionAlignmentMode.TwoAttachment
	alignPosition.Attachment0 = petAlign
	alignPosition.Attachment1 = target
	alignPosition.MaxForce = 25000
	alignPosition.Responsiveness = 18
	alignPosition.Parent = body

	local alignOrientation = Instance.new("AlignOrientation")
	alignOrientation.Mode = Enum.OrientationAlignmentMode.TwoAttachment
	alignOrientation.Attachment0 = petAlign
	alignOrientation.Attachment1 = target
	alignOrientation.MaxTorque = 25000
	alignOrientation.Responsiveness = 14
	alignOrientation.Parent = body

	model.Name = tostring(player.UserId)
	model:SetAttribute("OwnerUserId", player.UserId)
	model:SetAttribute("ItemId", itemId)
	PetModels.applyGlowLevel(model, glowLevelFor(player))
	model.Parent = petsFolder

	-- Let the owner's device simulate it, for the smoothest motion.
	local ok, err = pcall(function()
		body:SetNetworkOwner(player)
	end)
	if not ok then
		warn("[PetService] SetNetworkOwner failed: " .. tostring(err))
	end

	activePets[player] = model
end

-- Equip (and save the choice). Only works for owned pets.
function PetService.equip(player: Player, itemId: string)
	if not DataService.owns(player, itemId) then
		return
	end
	DataService.setEquipped(player, itemId)
	PetService.spawn(player, itemId)
end

function PetService.unequip(player: Player)
	DataService.setEquipped(player, nil)
	PetService.despawn(player)
end

-- Gold flash when the player jumps.
function PetService.glow(player: Player)
	local now = os.clock()
	if lastGlow[player] and now - lastGlow[player] < GLOW_COOLDOWN then
		return
	end
	lastGlow[player] = now

	local model = activePets[player]
	if not model or not model.PrimaryPart then
		return
	end

	local up = TweenInfo.new(0.12, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
	local down = TweenInfo.new(0.6, Enum.EasingStyle.Quad, Enum.EasingDirection.In)

	local light = model.PrimaryPart:FindFirstChild("Glow")
	if light and light:IsA("PointLight") then
		local tweenUp = TweenService:Create(light, up, { Brightness = 4 })
		tweenUp.Completed:Connect(function(state)
			if state == Enum.PlaybackState.Completed then
				local base = light:GetAttribute("BaseBrightness")
				TweenService:Create(light, down, { Brightness = if type(base) == "number" then base else 0 }):Play()
			end
		end)
		tweenUp:Play()
	end

	for _, part in model:GetDescendants() do
		if part:IsA("BasePart") and part:GetAttribute("GlowPart") then
			local baseColor = part:GetAttribute("BaseColor")
			local tweenUp = TweenService:Create(part, up, { Color = PetModels.GLOW_COLOR })
			tweenUp.Completed:Connect(function(state)
				if state == Enum.PlaybackState.Completed and typeof(baseColor) == "Color3" then
					TweenService:Create(part, down, { Color = baseColor }):Play()
				end
			end)
			tweenUp:Play()
		end
	end
end

local function onCharacterAdded(player: Player, character: Model)
	-- Wait for the body to exist, then bring the pet back.
	local root = character:WaitForChild("HumanoidRootPart", 10)
	if not root or player.Character ~= character then
		return
	end
	local data = DataService.get(player)
	if data and data.equipped and data.owned[data.equipped] then
		PetService.spawn(player, data.equipped)
	end
end

function PetService.init()
	petsFolder = workspace:FindFirstChild("ActivePets") :: Folder
	if not petsFolder then
		petsFolder = Instance.new("Folder")
		petsFolder.Name = "ActivePets"
		petsFolder.Parent = workspace
	end

	local remotes = ReplicatedStorage:WaitForChild("Remotes")
	local setPetEquipped = remotes:WaitForChild("SetPetEquipped") :: RemoteEvent
	local petJumped = remotes:WaitForChild("PetJumped") :: RemoteEvent

	-- Client asks to equip (itemId string) or unequip (false/nil).
	setPetEquipped.OnServerEvent:Connect(function(player: Player, itemId: any)
		if not equipLimiter:check(player.UserId) then
			return
		end
		if type(itemId) == "string" then
			local item = Items.byId[itemId]
			if item and item.kind == "Pet" and DataService.owns(player, itemId) then
				PetService.equip(player, itemId)
			end
		else
			PetService.unequip(player)
		end
		DataService.pushProfile(player)
	end)

	petJumped.OnServerEvent:Connect(function(player: Player)
		if not jumpLimiter:check(player.UserId) then
			return
		end
		PetService.glow(player)
	end)

	-- Bring the pet back after loading, and after every respawn.
	DataService.onLoaded(function(player: Player)
		if player.Character then
			onCharacterAdded(player, player.Character)
		end
	end)

	local function hookPlayer(player: Player)
		player.CharacterAdded:Connect(function(character)
			onCharacterAdded(player, character)
		end)
		player.CharacterRemoving:Connect(function()
			local model = activePets[player]
			if model then
				model:Destroy()
				activePets[player] = nil
			end
		end)
	end
	Players.PlayerAdded:Connect(hookPlayer)
	for _, player in Players:GetPlayers() do
		hookPlayer(player)
	end

	Players.PlayerRemoving:Connect(function(player)
		PetService.despawn(player)
		lastGlow[player] = nil
		equipLimiter:clear(player.UserId)
		jumpLimiter:clear(player.UserId)
	end)

	-- Safety net: if a pet ever gets stuck far away, snap it back.
	task.spawn(function()
		while true do
			task.wait(1)
			for player, model in activePets do
				local root = getRoot(player)
				local body = model.PrimaryPart
				if root and body and (body.Position - root.Position).Magnitude > SNAP_DISTANCE then
					model:PivotTo(root.CFrame * CFrame.new(TARGET_OFFSET))
				end
			end
		end
	end)
end

return PetService
