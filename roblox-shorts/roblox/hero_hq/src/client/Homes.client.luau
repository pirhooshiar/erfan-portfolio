--[[
	Homes (client)
	--------------
	Maple Lane: each house's Paint prompt is only shown to the player who
	moved into that house (the server also checks the owner). Everyone can
	still walk into every house.
]]

local Players = game:GetService("Players")

local player = Players.LocalPlayer

local root = workspace:WaitForChild("BrightvilleMapleLane", 120)
local folder = root and root:WaitForChild("Houses", 30)
if not folder then
	return
end

local function watch(house: Instance)
	if not house:IsA("Model") then
		return
	end
	local function update()
		local mine = house:GetAttribute("OwnerUserId") == player.UserId
		for _, d in house:GetDescendants() do
			if d:IsA("ProximityPrompt") and d.Name == "PaintPrompt" then
				d.Enabled = mine
			end
		end
	end
	house:GetAttributeChangedSignal("OwnerUserId"):Connect(update)
	house.DescendantAdded:Connect(function(d: Instance)
		if d:IsA("ProximityPrompt") and d.Name == "PaintPrompt" then
			update()
		end
	end)
	update()
end

for _, house in folder:GetChildren() do
	watch(house)
end
folder.ChildAdded:Connect(watch)
