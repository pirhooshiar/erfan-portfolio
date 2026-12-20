--[[
	PetClient
	---------
	Two small jobs for the local player's pet:
	  1. Bob it gently up and down by moving its target attachment. The pet's
	     physics runs on this device (network owner), so everyone sees the bob.
	  2. Tell the server when we jump, so the pet glows gold for everyone.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local player = Players.LocalPlayer
local petJumped = ReplicatedStorage:WaitForChild("Remotes"):WaitForChild("PetJumped") :: RemoteEvent

local TARGET_NAME = "HeroHQ_PetTarget"
local BOB_HEIGHT = 0.35
local BOB_SPEED = 2.2

local function hookCharacter(character: Model)
	local humanoid = character:WaitForChild("Humanoid", 10) :: Humanoid?
	if not humanoid then
		return
	end
	humanoid.StateChanged:Connect(function(_, newState)
		if newState == Enum.HumanoidStateType.Jumping then
			petJumped:FireServer()
		end
	end)
end

if player.Character then
	task.spawn(hookCharacter, player.Character)
end
player.CharacterAdded:Connect(hookCharacter)

RunService.RenderStepped:Connect(function()
	local character = player.Character
	local root = character and character:FindFirstChild("HumanoidRootPart")
	local target = root and root:FindFirstChild(TARGET_NAME)
	if target and target:IsA("Attachment") then
		local base = target:GetAttribute("BasePosition")
		if typeof(base) == "Vector3" then
			local t = os.clock()
			target.Position = base + Vector3.new(0, math.sin(t * BOB_SPEED) * BOB_HEIGHT, 0)
		end
	end
end)
