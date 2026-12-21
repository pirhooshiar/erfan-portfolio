--[[
	Boardwalk (client)
	------------------
	Small, client-only life for the Sunny Boardwalk (nothing here is seen by
	the server or other players' physics):

	  * the pedal boats bob and sway gently on the lake
	  * the arcade cabinet screens flicker through bright colours

	Waits for workspace.BrightvilleBoardwalk and quietly does nothing if the
	district is not in this place.
]]

local RunService = game:GetService("RunService")

local root = workspace:WaitForChild("BrightvilleBoardwalk", 30)
if not root then
	return
end

type Boat = { model: Model, pivot: CFrame, phase: number }
local boats: { Boat } = {}
local screens: { BasePart } = {}

for _, d in root:GetDescendants() do
	if d:IsA("Model") and d.Name == "PedalBoat" then
		table.insert(boats, { model = d, pivot = d:GetPivot(), phase = #boats * 1.7 })
	elseif d:IsA("BasePart") and d.Name == "ScreenGlow" then
		table.insert(screens, d)
	end
end

local SCREEN_COLORS = {
	Color3.fromRGB(110, 190, 255),
	Color3.fromRGB(255, 150, 196),
	Color3.fromRGB(150, 220, 80),
	Color3.fromRGB(255, 226, 130),
	Color3.fromRGB(255, 120, 90),
	Color3.fromRGB(120, 220, 180),
}

if #boats > 0 then
	RunService.RenderStepped:Connect(function()
		local t = os.clock()
		for _, b in boats do
			local bob = math.sin(t * 1.3 + b.phase) * 0.12
			local roll = math.sin(t * 0.9 + b.phase) * math.rad(2)
			b.model:PivotTo(b.pivot * CFrame.new(0, bob, 0) * CFrame.Angles(0, 0, roll))
		end
	end)
end

if #screens > 0 then
	task.spawn(function()
		local step = 0
		while true do
			step += 1
			for i, s in screens do
				if (i + step) % 3 == 0 then
					s.Color = SCREEN_COLORS[(i + step) % #SCREEN_COLORS + 1]
				end
			end
			task.wait(0.7)
		end
	end)
end
