--[[
	selftest.luau - proves the checks fire. Builds the place headless, plants
	one known bug per check (plus two allowed floaters that must NOT be
	reported), runs the checks and asserts on the findings.

	  lune run tests/selftest.luau -- --place build.rbxl --src src
]]

local process = require("@lune/process")
local roblox = require("@lune/roblox")

local Engine = require("./lib/engine")
local Build = require("./lib/build")
local Checks = require("./lib/checks")

local V = roblox.Vector3.new
local CF = roblox.CFrame
local Instance = roblox.Instance

local place, srcRoot
do
	local a = process.args
	for i = 1, #a do
		if a[i] == "--place" then
			place = a[i + 1]
		elseif a[i] == "--src" then
			srcRoot = a[i + 1]
		end
	end
end
assert(place, "--place required")
srcRoot = srcRoot or "src"

local failures = 0
local function expect(cond, what)
	print((if cond then "PASS " else "FAIL ") .. what)
	if not cond then
		failures += 1
	end
end

local game = Engine.loadPlace(place)
Build.run(game, {
	simSeconds = 0,
	afterBuild = function(ctx)
		local ws = ctx.workspace
		local planted = Instance.new("Model")
		planted.Name = "QA_Planted"
		planted.Parent = ws
		local function part(name, size, pos, parent)
			local p = Instance.new("Part")
			p.Name = name
			p.Size = size
			p.CFrame = CF.new(pos)
			p.Anchored = true
			p.CanCollide = true
			p.Parent = parent or planted
			return p
		end
		-- 1. Floating cube in the open.
		part("FloatCube", V(2, 2, 2), V(-150, 20, 150))
		-- 2. Allowed floaters: by name and by attribute.
		part("QA_Balloon", V(2, 2, 2), V(-150, 20, 160))
		local tagged = part("Tagged", V(2, 2, 2), V(-150, 20, 170))
		tagged:SetAttribute("QAAllowFloat", true)
		-- 3. Buried part.
		part("Lost", V(2, 2, 2), V(-150, -3, 150))
		-- 4. Blocker on the spawn.
		local spawn = ws:FindFirstChildOfClass("SpawnLocation")
		local sp = spawn.CFrame.Position
		part("SpawnBlocker", V(3, 5, 3), sp + V(0, 3, 0))
		-- 5. A Cheer Star inside a solid block, and an unreachable star.
		local qs = ctx.questSpots
		local stars = table.clone(qs.stars)
		part("StarCage", V(4, 4, 4), stars[2])
		table.insert(stars, V(-150, 40, 190))
		local qs2 = table.clone(qs)
		qs2.stars = stars
		ctx.questSpots = qs2
		-- 6. Decor bench on the road and one inside a house.
		local decor = ws:FindFirstChild("BrightvilleDecor")
		local bench = decor:FindFirstChild("Bench")
		local onRoad = bench:Clone()
		onRoad.Name = "PlantedRoadBench"
		onRoad.Parent = decor
		onRoad:PivotTo(CF.new(150, 0.2, 80))
		local house = ws.Brightville.Houses:FindFirstChild("House", true)
		local hcf = Engine.modelBounds(house)
		local inHouse = bench:Clone()
		inHouse.Name = "PlantedHouseBench"
		inHouse.Parent = decor
		inHouse:PivotTo(CF.new(hcf.Position.X, 0.2, hcf.Position.Z))
		-- 7. A runtime error from a spawned thread.
		Engine.currentStep = "planted"
		Engine.task.spawn(function()
			error("planted runtime error")
		end)
		Engine.invalidate()

		local findings = Checks.run(ctx)
		local function has(check, pattern)
			for _, f in findings do
				if f.check == check and (string.find(f.title or "", pattern, 1, true) or string.find(f.where or "", pattern, 1, true) or string.find(f.detail or "", pattern, 1, true)) then
					return f
				end
			end
			return nil
		end
		expect(has("floating", "FloatCube") ~= nil, "floating cube is reported")
		expect(has("floating", "QA_Balloon") == nil, "balloon (allowed by name) is not reported")
		expect(has("floating", "Tagged") == nil, "QAAllowFloat attribute is honoured")
		expect(has("buried", "QA_Planted.Lost") ~= nil, "buried part is reported")
		expect(has("spawn_npc", "SpawnBlocker") ~= nil, "spawn blocker is reported")
		expect(has("quest_spots", "Cheer Star #2 is inside solid") ~= nil, "star inside a solid is reported")
		expect(has("quest_spots", "Cheer Star #" .. #stars .. " is") ~= nil, "unreachable star is reported")
		expect(has("placements", "PlantedRoadBench stands on the road") ~= nil, "decor on the road is reported")
		expect(has("placements", "PlantedHouseBench") ~= nil, "decor inside a house is reported")
		local logged = false
		for _, l in Engine.log do
			if string.find(l.text, "planted runtime error", 1, true) then
				logged = true
			end
		end
		expect(logged, "runtime error in a spawned thread is captured")
	end,
})
print(failures == 0 and "SELFTEST OK" or ("SELFTEST FAILURES: " .. failures))
process.exit(failures == 0 and 0 or 1)
