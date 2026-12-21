--[[
	Vehicles (client)
	-----------------
	While you sit in one of the Car Lot's cars (workspace.PlayerCars), hide
	proximity prompts on your screen, so the car's own "Get in" prompt and
	the shops you drive past don't pop up while you drive. They come back as
	soon as you get out (jump). Nothing else runs here: the server drives.
]]

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")

local player = Players.LocalPlayer

local function inCar(humanoid: Humanoid): boolean
	local seat = humanoid.SeatPart
	local cars = workspace:FindFirstChild("PlayerCars")
	return seat ~= nil and cars ~= nil and seat:IsDescendantOf(cars)
end

local function onCharacter(character: Model)
	ProximityPromptService.Enabled = true
	local humanoid = character:WaitForChild("Humanoid", 10)
	if not humanoid or not humanoid:IsA("Humanoid") then
		return
	end
	local h = humanoid :: Humanoid
	h:GetPropertyChangedSignal("SeatPart"):Connect(function()
		ProximityPromptService.Enabled = not inCar(h)
	end)
	h.Died:Connect(function()
		ProximityPromptService.Enabled = true
	end)
end

if player.Character then
	task.spawn(onCharacter, player.Character)
end
player.CharacterAdded:Connect(onCharacter)
