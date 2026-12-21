--[[
	City
	----
	The "come back tomorrow" layer of Brightville (built after WorldBuilder and
	Decor; everything goes under workspace.BrightvilleCity):

	  * DanceStage  - a lit stage with pulsing floor tiles and speaker stacks
	  * Welcome     - spawn ring, WELCOME arch, tips board, fingerpost
	  * PlayPark    - trampolines and a bounce-only cloud (west of the plaza)
	  * RooftopRun  - a mini obby up the gym, roof stars, and a slide down
	  * Hoops       - grab a basketball in the gym and shoot baskets
	  * DayNight    - a gentle 20-minute day with a short night and fireworks
	  * Shop        - a DISABLED stub for later cosmetics (sells nothing)

	Two calls from Main.server.luau:

	    City.build()  -- right after Decor, BEFORE Life (Life's dancers and
	                  -- walkers read the floor height, so the stage must exist)
	    City.init()   -- after QuestService (needs GlowService for rewards)

	City.build() skips the work if workspace.BrightvilleCity already exists,
	so it can be baked in Studio Edit mode like the WorldBuilder.
	Client side: src/client/City.client.luau.
]]

local DanceStage = require(script.Parent.DanceStage)
local Welcome = require(script.Parent.Welcome)
local PlayPark = require(script.Parent.PlayPark)
local RooftopRun = require(script.Parent.RooftopRun)
local Hoops = require(script.Parent.Hoops)
local DayNight = require(script.Parent.DayNight)
local Shop = require(script.Parent.Shop)

local City = {}

local ROOT_NAME = "BrightvilleCity"
local initialized = false

local function try(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if not ok then
		warn(string.format("[City] %s failed: %s", name, tostring(err)))
	end
end

function City.build(): Instance
	local existing = workspace:FindFirstChild(ROOT_NAME)
	if existing then
		return existing
	end
	local root = Instance.new("Model")
	root.Name = ROOT_NAME

	local decorBuilders = nil
	try("Decor builders", function()
		decorBuilders = require(script.Parent.Parent.world.Decor).builders
	end)
	try("DanceStage", function()
		DanceStage.build(root)
	end)
	try("Welcome", function()
		Welcome.build(root)
	end)
	try("PlayPark", function()
		PlayPark.build(root, decorBuilders)
	end)
	try("RooftopRun", function()
		RooftopRun.build(root)
	end)
	try("Hoops", function()
		Hoops.build(root)
	end)

	local count = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			count += 1
		end
	end
	root:SetAttribute("PartCount", count)
	root.Parent = workspace
	print(string.format("[City] Brightville city pieces ready: %d parts.", count))
	return root
end

function City.init()
	if initialized then
		return
	end
	initialized = true
	if not workspace:FindFirstChild(ROOT_NAME) then
		City.build()
	end

	local life = nil
	try("Life", function()
		life = require(script.Parent.Parent.world.Life)
	end)
	try("DayNight", function()
		DayNight.start(life)
	end)
	try("Hoops", function()
		local GlowService = require(script.Parent.Parent.games.GlowService)
		local audio = if life then (life :: any).AUDIO else nil
		Hoops.start(GlowService.grant, audio)
	end)
	try("Shop", Shop.init) -- disabled: does nothing
end

return City
