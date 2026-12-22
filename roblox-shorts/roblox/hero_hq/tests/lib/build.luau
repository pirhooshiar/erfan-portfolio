--[[
	build.luau - runs the server build steps headless, in the same order as
	src/server/Main.server.luau, and returns what happened.

	Steps run (each only if its module exists):
	  WorldBuilder.build, NPCs.init, world.Decor.init, city.City.build,
	  HeroPark (build/init, wherever it lives), world.Life.init, city.City.init
	Then the clock runs for `simSeconds` fake seconds with Heartbeat firing so
	loops (Life's people and traffic, DayNight, Hoops) get exercised.

	DataService, PetService, CodeService, Glow/Star/QuestService and
	FilmService are NOT run (they need players / DataStores / assets).
	QuestSpots is loaded as data and checked by checks.luau.
]]

local Engine = require("./engine")

local Build = {}

local function findModule(root, path: string)
	local inst = root
	for part in string.gmatch(path, "[^%.]+") do
		inst = inst and inst:FindFirstChild(part)
	end
	if inst and inst:IsA("ModuleScript") then
		return inst
	end
	return nil
end

local function findByName(root, name: string)
	for _, d in root:GetDescendants() do
		if d.Name == name and d:IsA("ModuleScript") then
			return d
		end
	end
	return nil
end

function Build.run(game, opts)
	opts = opts or {}
	Engine.install(game)
	local workspace = game:GetService("Workspace")
	local HeroHQ = game:GetService("ServerScriptService"):FindFirstChild("HeroHQ")
	assert(HeroHQ, "ServerScriptService.HeroHQ missing from the place")

	local results = {}
	local function step(name, module, fnName)
		if not module then
			table.insert(results, { name = name, ran = false, note = "module not present" })
			return nil
		end
		Engine.currentStep = name
		Engine.invalidate()
		local t0 = os.clock()
		local ret
		local ok, err = xpcall(function()
			local mod = Engine.require(module)
			local fn = mod[fnName]
			if type(fn) ~= "function" then
				error(string.format("%s has no function %s", module:GetFullName(), fnName))
			end
			ret = fn()
		end, function(e)
			local ok2, tb = pcall(debug.traceback, tostring(e), 2)
			return if ok2 then tb else tostring(e)
		end)
		Engine.invalidate()
		local r =
			{ name = name, ran = true, ok = ok, err = (not ok) and tostring(err) or nil, seconds = os.clock() - t0 }
		if not ok then
			Engine.record("error", name .. " failed: " .. tostring(err))
		end
		table.insert(results, r)
		return ret
	end

	step("WorldBuilder", findModule(HeroHQ, "WorldBuilder"), "build")
	local npcs = findModule(HeroHQ, "NPCs")
	if npcs then
		local mod = nil
		pcall(function()
			mod = Engine.require(npcs)
		end)
		step("NPCs", npcs, if mod and mod.init then "init" else "build")
	end
	step("Decor", findModule(HeroHQ, "world.Decor"), "init")
	local city = findModule(HeroHQ, "city.City")
	step("City.build", city, "build")
	-- New districts (Dec 21): build() is static parts, init() is runtime.
	local districts = {
		{ "Boardwalk", findModule(HeroHQ, "boardwalk.Boardwalk") },
		{ "Landmarks", findModule(HeroHQ, "landmarks.Landmarks") },
		{ "MiniGames", findModule(HeroHQ, "minigames.MiniGames") },
		{ "CityRP", findModule(HeroHQ, "cityrp.CityRP") },
		{ "Homes", findModule(HeroHQ, "homes.Homes") },
		{ "Vehicles", findModule(HeroHQ, "vehicles.Vehicles") },
		{ "StreetLife", findModule(HeroHQ, "streetlife.StreetLife") },
		{ "Islands", findModule(HeroHQ, "islands.Islands") },
	}
	for _, d in districts do
		if d[2] then
			step(d[1] .. ".build", d[2], "build")
		end
	end
	local heroPark = findByName(HeroHQ, "HeroPark")
	if heroPark then
		local mod = nil
		pcall(function()
			mod = Engine.require(heroPark)
		end)
		step("HeroPark", heroPark, if mod and mod.build then "build" else "init")
	else
		table.insert(results, { name = "HeroPark", ran = false, note = "module not present" })
	end
	step("Life", findModule(HeroHQ, "world.Life"), "init")
	if city and opts.runtime ~= false then
		step("City.init", city, "init")
	end
	if heroPark and opts.runtime ~= false then
		local mod = nil
		pcall(function()
			mod = Engine.require(heroPark)
		end)
		if mod and mod.build and mod.init then
			-- Main.server.luau calls HeroPark.init (build is skipped: already built), which starts it.
			step("HeroPark.init", heroPark, "init")
		end
	end

	if opts.runtime ~= false then
		for _, d in districts do
			if d[2] then
				step(d[1] .. ".init", d[2], "init")
			end
		end
	end

	-- QuestSpots (shared data).
	local questSpots = nil
	local qsMod = findModule(game:GetService("ReplicatedStorage"), "Shared.QuestSpots")
	if qsMod then
		Engine.currentStep = "QuestSpots"
		local ok, err = pcall(function()
			questSpots = Engine.require(qsMod)
		end)
		if not ok then
			Engine.record("error", "QuestSpots failed to load: " .. tostring(err))
		end
	end
	local layout = nil
	pcall(function()
		layout = Engine.require(game:GetService("ReplicatedStorage").Shared.Layout)
	end)
	local decor = nil
	pcall(function()
		decor = Engine.require(findModule(HeroHQ, "world.Decor"))
	end)

	-- Snapshot the static world right after the build (before simulation moves people).
	Engine.invalidate()
	local out = {
		steps = results,
		questSpots = questSpots,
		layout = layout,
		decor = decor,
		workspace = workspace,
		HeroHQ = HeroHQ,
	}
	if opts.afterBuild then
		Engine.currentStep = "checks"
		opts.afterBuild(out)
	end

	-- Simulate.
	local sim = opts.simSeconds or 20
	if sim > 0 then
		Engine.currentStep = "simulate"
		local t = 0
		while t < sim do
			Engine.task.wait(0.5)
			Engine.heartbeat:Fire(1 / 30)
			t += 0.5
			if opts.onTick then
				opts.onTick(out, t)
			end
		end
	end
	Engine.currentStep = "done"
	Engine.invalidate()
	return out
end

return Build
