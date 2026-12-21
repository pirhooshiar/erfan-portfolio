--[[
	StreetLife (client)
	-------------------
	Cycles the Main Street traffic lights built by
	src/server/streetlife/Signals.luau: green, then amber, then red. Every
	client runs the same cycle from the server clock (plus each light's
	"Phase" attribute), so everyone sees the same colours. Only lamp colours
	(and the little PointLight's colour) change. Purely decorative.
]]

local CollectionService = game:GetService("CollectionService")

local TAG = "BrightvilleSignal"
local PERIOD = 18 -- seconds per full cycle
local GREEN = 9
local AMBER = 2.5

-- Keep in step with Signals.ON / Signals.OFF on the server.
local ON: { [string]: Color3 } = {
	Red = Color3.fromRGB(255, 64, 52),
	Amber = Color3.fromRGB(255, 184, 40),
	Green = Color3.fromRGB(70, 235, 110),
}
local OFF: { [string]: Color3 } = {
	Red = Color3.fromRGB(70, 26, 26),
	Amber = Color3.fromRGB(74, 58, 22),
	Green = Color3.fromRGB(22, 62, 34),
}
local LAMPS = { "Red", "Amber", "Green" }

local function stateAt(t: number): string
	local s = t % PERIOD
	if s < GREEN then
		return "Green"
	elseif s < GREEN + AMBER then
		return "Amber"
	end
	return "Red"
end

-- Returns false if the head's lamps have not streamed in yet.
local function apply(head: Instance, state: string): boolean
	local found = false
	for _, name in LAMPS do
		local lamp = head:FindFirstChild(name)
		if lamp and lamp:IsA("BasePart") then
			lamp.Color = if name == state then ON[name] else OFF[name]
			found = true
		end
	end
	local housing = head:FindFirstChild("Housing")
	local light = housing and housing:FindFirstChildOfClass("PointLight")
	if light then
		light.Color = ON[state]
	end
	return found
end

local heads: { [Instance]: string } = {}

local function add(head: Instance)
	heads[head] = ""
end

for _, head in CollectionService:GetTagged(TAG) do
	add(head)
end
CollectionService:GetInstanceAddedSignal(TAG):Connect(add)
CollectionService:GetInstanceRemovedSignal(TAG):Connect(function(head: Instance)
	heads[head] = nil
end)

while true do
	local now = workspace:GetServerTimeNow()
	for head, last in heads do
		local phase = head:GetAttribute("Phase")
		local state = stateAt(now + (if type(phase) == "number" then phase else 0))
		if state ~= last and apply(head, state) then
			heads[head] = state
		end
	end
	task.wait(0.25)
end
