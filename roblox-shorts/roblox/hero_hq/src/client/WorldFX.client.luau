--[[
	WorldFX
	-------
	Smooth, client-side motion that makes Brightville feel alive (and looks
	great on camera because it runs every frame on this device):
	  * the Ferris wheel turns slowly and its carts stay upright,
	  * the giant screen cycles friendly messages,
	  * the counter on Max Shine's glove ticks up now and then.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Layout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Layout"))

local WHEEL_SPEED = 0.05 -- radians per second (slow and calm)

local world = workspace:WaitForChild("Brightville", 30)
if not world then
	warn("[WorldFX] Brightville not found; skipping world effects.")
	return
end
local plaza = world:WaitForChild("Plaza", 10)

---------------------------------------------------------------------------
-- Ferris wheel
---------------------------------------------------------------------------

local ferris = plaza and plaza:WaitForChild("FerrisWheel", 10)
if ferris then
	local wheel = ferris:WaitForChild("Wheel", 10) :: Model?
	local cartsFolder = ferris:WaitForChild("Carts", 10)
	local center = ferris:GetAttribute("Center")
	local radius = ferris:GetAttribute("Radius")
	if typeof(center) ~= "Vector3" then
		center = Layout.Ferris.center
	end
	if type(radius) ~= "number" then
		radius = Layout.Ferris.radius
	end

	if wheel then
		local basePivot = CFrame.new(center)
		local carts = {}
		if cartsFolder then
			for _, cart in cartsFolder:GetChildren() do
				if cart:IsA("Model") then
					local angle0 = cart:GetAttribute("Angle0")
					table.insert(carts, { model = cart, angle0 = if type(angle0) == "number" then angle0 else 0 })
				end
			end
		end

		local angle = 0
		RunService.RenderStepped:Connect(function(dt)
			-- Film set: a scene can hold the wheel at a fixed angle.
			local held = workspace:GetAttribute("FilmWheelAngle")
			if type(held) == "number" then
				angle = held
			else
				angle += dt * WHEEL_SPEED
			end
			wheel:PivotTo(basePivot * CFrame.Angles(0, 0, angle))
			for _, cart in carts do
				local a = cart.angle0 + angle
				local hang = center + Vector3.new(math.cos(a) * radius, math.sin(a) * radius, 0)
				cart.model:PivotTo(CFrame.new(hang))
			end
		end)
	end
end

---------------------------------------------------------------------------
-- Giant screen ticker
---------------------------------------------------------------------------

local messages = {
	"WELCOME TO BLOKKO HERO HQ!",
	"FIND THE SECRET CODE AT THE END OF BLOKKO'S VIDEO",
	"CHEER FOR YOUR HERO!",
	"COLLECT ALL 4!",
	"HAVE YOU MET GLOOM? SAY HI!",
}

local screen = plaza and plaza:WaitForChild("GiantScreen", 10)
local panel = screen and screen:WaitForChild("Panel", 10)
local ticker = panel and panel:FindFirstChild("Ticker", true)
if ticker and ticker:IsA("TextLabel") then
	task.spawn(function()
		local index = 1
		while ticker.Parent do
			ticker.Text = messages[index]
			index = index % #messages + 1
			task.wait(4)
		end
	end)
end

---------------------------------------------------------------------------
-- Max Shine's glove counter
---------------------------------------------------------------------------

task.spawn(function()
	local npcs = workspace:WaitForChild("HeroNPCs", 30)
	local max = npcs and npcs:WaitForChild("Max Shine", 30)
	local screenPart = max and max:WaitForChild("GloveCounter", 10)
	local digits = screenPart and screenPart:FindFirstChild("Digits", true)
	if not (digits and digits:IsA("TextLabel")) then
		return
	end
	local count = 42
	while digits.Parent do
		task.wait(0.8 + math.random() * 1.6)
		count = (count + math.random(1, 3)) % 10000
		digits.Text = string.format("%04d", count)
	end
end)
