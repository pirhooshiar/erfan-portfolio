--[[
	checks.luau - static world checks on the headless-built place.

	Every finding is a table:
	  { key, sev ("P0".."P3"), check, title, where, pos (Vector3?), detail, hint }
	`key` is stable between runs (used to diff against a baseline run).

	Checks (see tests/README.md for the exact rules and their known blind spots):
	  floating      anchored parts / groups not connected to the ground
	  buried        parts sunk below the ground (Y < -0.5), foundations excepted
	  spawn_npc     solid parts crowding the SpawnLocation, NPC spots, code kiosk
	  quest_spots   Cheer Stars / quest items / secrets inside solids or unreachable
	  placements    Decor / Life / City pieces on roads, inside buildings or clipping
	  totals        part counts (warn above PART_BUDGET)
]]

local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local Engine = require("./engine")

local V = roblox.Vector3.new
local CF = roblox.CFrame

local Checks = {}

Checks.PART_BUDGET = 8000
Checks.FLOAT_TOL = 0.5 -- studs: gap that still counts as touching
Checks.GROUND_TOL = 0.5 -- studs: a part whose bottom is at or below this Y stands on the ground
Checks.FOOTPRINT = 2 -- studs: how far around a part we look for support below
Checks.GROUND_HALF = 400 -- the Ground part is 800 x 800, centred on 0
Checks.REACH_HEIGHT = 10 -- studs above the surface below before a spot counts as "high"

-- Intentional floaters: any part whose name, or any ancestor's name, contains
-- one of these words (lower case) is never reported as floating.
Checks.FLOAT_OK_WORDS = {
	"balloon", "cloud", "bird", "butterfly", "flyer", "flyclock", "bulb", "lantern", "light",
	"bunting", "pennant", "flag", "confetti", "sparkle", "firework", "spray", "jet", "plume",
	"string", "wire", "rope", "chain", "cable", "rainbow", "glow", "beam", "particle", "emitter",
	"halo", "sensor", "hitbox", "zone", "trigger",
	-- things that float on Terrain water (terrain is not modelled by the harness)
	"lily", "boat", "buoy", "raft", "duck",
}
-- Obby / parkour platforms float on purpose but are still listed (as P3) so a
-- wrong height gets noticed: a part (or its parent) named like a platform,
-- inside a model named like a course.
Checks.OBBY_PART_WORDS = { "step", "climb", "platform", "checkpoint", "pad", "stepping", "ledge" }
Checks.OBBY_ROOT_WORDS = { "course", "obby", "rooftoprun", "parkour" }
-- ...or that carries one of these attributes set to true (put it on the part or a model).
-- (any non-false value counts, so HeroPark's HPMotion = "spin"/"slide"/"bob" models are allowed: they move).
Checks.FLOAT_OK_ATTRS = { "QAAllowFloat", "Floating", "Hanging", "HPMotion" }

-- Below-ground parts that are fine (sunk on purpose).
Checks.BURIED_OK_WORDS = { "foundation", "footing", "base", "plinth", "pile", "anchor", "under", "basement", "root", "curb", "ground", "hill" }

-- Road surfaces (Decor's ROAD_WORDS, minus things that are only named after streets).
Checks.ROAD_WORDS = { "road", "asphalt", "lane", "crosswalk" }
Checks.NOT_ROAD_WORDS = { "lamp", "sign", "light", "pole" }

-- Decor kinds that are effects (live in the air / on structures), skipped by the placement checks.
Checks.DECOR_EFFECTS = { FountainSpray = true, Flyers = true, FlyClock = true, Sparkles = true, Confetti = true, FerrisTrim = true }

---------------------------------------------------------------------------
-- Helpers
---------------------------------------------------------------------------
local function lower(s)
	return string.lower(s)
end

local function hasWord(name: string, words): string?
	local n = lower(name)
	for _, w in words do
		if string.find(n, w, 1, true) then
			return w
		end
	end
	return nil
end

local function fmtV(p)
	if not p then
		return "-"
	end
	return string.format("(%.1f, %.1f, %.1f)", p.X, p.Y, p.Z)
end
Checks.fmtV = fmtV

-- Point inside a part's real shape (Block / Ball / Cylinder; wedges count as boxes).
local function pointInShape(cf, size, shape, p, grow)
	grow = grow or 0
	local l = cf:PointToObjectSpace(p)
	if shape and string.find(shape, "Ball", 1, true) then
		return l.Magnitude <= math.min(size.X, size.Y, size.Z) / 2 + grow
	elseif shape and string.find(shape, "Cylinder", 1, true) then
		local r = math.min(size.Y, size.Z) / 2 + grow
		return math.abs(l.X) <= size.X / 2 + grow and (l.Y * l.Y + l.Z * l.Z) <= r * r
	end
	return math.abs(l.X) <= size.X / 2 + grow and math.abs(l.Y) <= size.Y / 2 + grow and math.abs(l.Z) <= size.Z / 2 + grow
end
local function pointInBox(cf, size, p, grow)
	return pointInShape(cf, size, nil, p, grow)
end
local function pointInRec(r, p, grow)
	return pointInShape(r.cf, r.size, r.shape, p, grow)
end

-- Approximate volume of part A that lies inside part B (n^3 samples of A's box,
-- kept only where they are inside A's real shape).
local function overlapVolume(a, b, n)
	n = n or 4
	local inside, inA = 0, 0
	local sx, sy, sz = a.size.X, a.size.Y, a.size.Z
	for i = 0, n - 1 do
		for j = 0, n - 1 do
			for k = 0, n - 1 do
				local lp = V((i + 0.5) / n - 0.5, (j + 0.5) / n - 0.5, (k + 0.5) / n - 0.5)
				local wp = a.cf:PointToWorldSpace(V(lp.X * sx, lp.Y * sy, lp.Z * sz))
				if a.shape == nil or pointInRec(a, wp, 0) then
					inA += 1
					if pointInRec(b, wp, 0) then
						inside += 1
					end
				end
			end
		end
	end
	if inA == 0 then
		return 0
	end
	local vol = sx * sy * sz
	if a.shape and string.find(a.shape, "Ball", 1, true) then
		vol = 4 / 3 * math.pi * (math.min(sx, sy, sz) / 2) ^ 3
	elseif a.shape and string.find(a.shape, "Cylinder", 1, true) then
		vol = sx * math.pi * (math.min(sy, sz) / 2) ^ 2
	end
	return inside / inA * vol
end

local function aabbGap(a, b)
	local gx = math.max(0, b.x0 - a.x1, a.x0 - b.x1)
	local gy = math.max(0, b.y0 - a.y1, a.y0 - b.y1)
	local gz = math.max(0, b.z0 - a.z1, a.z0 - b.z1)
	return gx, gy, gz
end

local function relPath(inst, workspace)
	local parts = {}
	local node = inst
	while node and node ~= workspace and node.Parent do
		table.insert(parts, 1, node.Name)
		node = node.Parent
	end
	return table.concat(parts, ".")
end

---------------------------------------------------------------------------
-- Source locator: finds `"Name"` literals in src/ to point at the builder line.
---------------------------------------------------------------------------
local srcFiles = nil
local function loadSources(srcRoot)
	if srcFiles then
		return srcFiles
	end
	srcFiles = {}
	local function walk(dir)
		local ok, entries = pcall(fs.readDir, dir)
		if not ok then
			return
		end
		table.sort(entries)
		for _, name in entries do
			local p = dir .. "/" .. name
			if fs.isDir(p) then
				walk(p)
			elseif string.match(name, "%.luau$") then
				local lines = {}
				for line in string.gmatch(fs.readFile(p) .. "\n", "([^\n]*)\n") do
					table.insert(lines, line)
				end
				table.insert(srcFiles, { path = p, rel = string.sub(p, #srcRoot - 2), lines = lines })
			end
		end
	end
	walk(srcRoot)
	return srcFiles
end

local locateCache = {}
-- preferWords: file path substrings to try first (e.g. "WorldBuilder").
function Checks.locate(srcRoot, name: string, prefer: string?): string
	local key = name .. "|" .. tostring(prefer)
	if locateCache[key] then
		return locateCache[key]
	end
	local files = loadSources(srcRoot)
	local needle = '"' .. name .. '"'
	local found = nil
	for pass = 1, 2 do
		for _, f in files do
			if pass == 2 or (prefer and string.find(f.rel, prefer, 1, true)) then
				for i, line in f.lines do
					if string.find(line, needle, 1, true) then
						found = f.rel .. ":" .. i
						break
					end
				end
			end
			if found then
				break
			end
		end
		if found then
			break
		end
	end
	locateCache[key] = found or "?"
	return locateCache[key]
end

-- Which file builds a top-level model.
local OWNER_FILE = {
	Brightville = "server/WorldBuilder.luau",
	BrightvilleDecor = "server/world/Decor.luau",
	BrightvilleLife = "server/world/Life.luau",
	BrightvilleCity = "server/city/",
	HeroNPCs = "server/NPCs.luau",
	HeroPark = "server/world/HeroPark.luau",
	SpawnLocation = "default.project.json",
	Ground = "default.project.json",
}
local CITY_FILES = {
	Welcome = "city/Welcome.luau",
	PlayPark = "city/PlayPark.luau",
	RooftopAndSlide = "city/RooftopRun.luau",
	Hoops = "city/Hoops.luau",
	DanceStage = "city/DanceStage.luau",
}

---------------------------------------------------------------------------
-- Decor placements (re-implements Decor's expandRows so we can map models
-- back to PLACEMENTS entries and their source lines).
---------------------------------------------------------------------------
local function expandRows(list)
	local out = {}
	for i, p in list do
		if p.kind ~= "streetRow" then
			table.insert(out, { p = p, src = i })
			continue
		end
		local from, to = p.from, p.to
		local flat = V(to.X - from.X, 0, to.Z - from.Z)
		local len = flat.Magnitude
		local dir = flat.Unit
		local normal = V(-dir.Z, 0, dir.X)
		local spacing = p.spacing or 16
		local offset = p.offset or 8
		local pattern = p.pattern or { "lamp", "bench", "planter" }
		for _, side in { -1, 1 } do
			local k = 0
			local t = if side < 0 then spacing / 2 else spacing
			while t <= len - 1 do
				local pos = from + dir * t + normal * side * offset
				table.insert(out, { p = { kind = pattern[k % #pattern + 1], at = pos }, src = i, row = true })
				k += 1
				t += spacing
			end
		end
	end
	return out
end

local function placementLines(srcRoot)
	local files = loadSources(srcRoot)
	for _, f in files do
		if string.find(f.rel, "world/Decor.luau", 1, true) then
			local lines = {}
			local inBlock = false
			for i, line in f.lines do
				if string.find(line, "^local PLACEMENTS") then
					inBlock = true
				elseif inBlock and string.find(line, "^Decor%.PLACEMENTS") then
					break
				elseif inBlock and string.find(line, "{%s*kind%s*=") then
					table.insert(lines, i)
				end
			end
			return f.rel, lines
		end
	end
	return "server/world/Decor.luau", {}
end

---------------------------------------------------------------------------
-- Main
---------------------------------------------------------------------------
function Checks.run(ctx)
	local workspace = ctx.workspace
	local srcRoot = ctx.srcRoot
	local findings = {}
	local stats = {}
	local function add(f)
		f.key = f.key or (f.check .. "|" .. (f.where or "") .. "|" .. (f.title or ""))
		table.insert(findings, f)
	end

	-- Collect every BasePart with metadata ---------------------------------
	local recs = {}
	local byPart = {}
	local floatOkCache = {}
	local function floatOk(inst)
		if inst == workspace or inst == nil then
			return false
		end
		local c = floatOkCache[inst]
		if c ~= nil then
			return c
		end
		local ok = hasWord(inst.Name, Checks.FLOAT_OK_WORDS) ~= nil
		if not ok then
			for _, a in Checks.FLOAT_OK_ATTRS do
				local okA, v = pcall(function()
					return inst:GetAttribute(a)
				end)
				if okA and v ~= nil and v ~= false then
					ok = true
					break
				end
			end
		end
		if not ok then
			ok = floatOk(inst.Parent)
		end
		floatOkCache[inst] = ok
		return ok
	end
	local function rigOf(inst)
		local node = inst.Parent
		while node and node ~= workspace do
			if node:IsA("Model") and node:FindFirstChildOfClass("Humanoid") then
				return node
			end
			node = node.Parent
		end
		return nil
	end
	local function topOf(inst)
		local node = inst
		while node.Parent and node.Parent ~= workspace do
			node = node.Parent
		end
		return node
	end
	-- "Owner" = the unit that is built as one piece (used for clipping checks).
	local function ownerOf(inst, top)
		if top.Name == "BrightvilleDecor" or top.Name == "BrightvilleCity" or top.Name == "HeroNPCs" or top.Name == "HeroPark" then
			local node = inst
			while node.Parent and node.Parent ~= top do
				node = node.Parent
			end
			return node
		end
		if top.Name == "BrightvilleLife" then
			local node = inst
			while node.Parent and node.Parent.Parent and node.Parent.Parent ~= top do
				node = node.Parent
			end
			return node
		end
		return top
	end

	for _, d in workspace:GetDescendants() do
		if d:IsA("BasePart") and d.ClassName ~= "Terrain" then
			local r = Engine.partRecord(d)
			r.top = topOf(d)
			r.owner = ownerOf(d, r.top)
			r.rig = rigOf(d)
			r.anchored = Engine.safeGet(d, "Anchored", false)
			r.visible = r.transparency < 1
			r.floatOk = floatOk(d)
			r.name = d.Name
			table.insert(recs, r)
			byPart[d] = r
		end
	end
	stats.parts = #recs

	-- Grid over our records --------------------------------------------------
	local CELL = 16
	local cells = {}
	local ground = workspace:FindFirstChild("Ground")
	for _, r in recs do
		if r.part ~= ground then
			for cx = math.floor(r.x0 / CELL), math.floor(r.x1 / CELL) do
				for cz = math.floor(r.z0 / CELL), math.floor(r.z1 / CELL) do
					local k = cx * 100003 + cz
					cells[k] = cells[k] or {}
					table.insert(cells[k], r)
				end
			end
		end
	end
	local function near(x0, z0, x1, z1)
		local seen, out = {}, {}
		for cx = math.floor(x0 / CELL), math.floor(x1 / CELL) do
			for cz = math.floor(z0 / CELL), math.floor(z1 / CELL) do
				for _, r in cells[cx * 100003 + cz] or {} do
					if not seen[r] then
						seen[r] = true
						table.insert(out, r)
					end
				end
			end
		end
		return out
	end
	local function onMap(x, z)
		return math.abs(x) <= Checks.GROUND_HALF and math.abs(z) <= Checks.GROUND_HALF
	end
	local function hint(r)
		local topName = r.top.Name
		local file = OWNER_FILE[topName] or "?"
		if topName == "BrightvilleCity" then
			file = "server/" .. (CITY_FILES[r.owner.Name] or "city/")
		end
		local line = Checks.locate(srcRoot, r.name, string.match(file, "([%w_]+)%.luau$") or file)
		return line ~= "?" and line or file
	end

	-- Totals ----------------------------------------------------------------
	local perTop, perSecond = {}, {}
	for _, r in recs do
		local tn = r.top.Name
		perTop[tn] = (perTop[tn] or 0) + 1
		local second = r.part
		while second.Parent and second.Parent ~= r.top and second.Parent ~= workspace do
			second = second.Parent
		end
		local sk = if r.top == r.part then tn else tn .. "." .. second.Name
		perSecond[sk] = (perSecond[sk] or 0) + 1
	end
	stats.perTop = perTop
	stats.perSecond = perSecond
	if #recs > Checks.PART_BUDGET then
		add({ sev = "P2", check = "totals", title = "Part count over budget", where = "workspace", detail = string.format("%d parts > %d budget", #recs, Checks.PART_BUDGET), key = "totals|budget" })
	end

	-----------------------------------------------------------------------
	-- 1. Floating: union-find over touching anchored parts.
	-----------------------------------------------------------------------
	local tol = Checks.FLOAT_TOL
	local graph = {}
	for _, r in recs do
		if r.anchored and not r.rig and (r.visible or r.collide) and r.part ~= ground and r.top.Name ~= "BrightvilleLife" then
			table.insert(graph, r)
			r.inGraph = true
		end
	end
	local parent = {}
	local function find(r)
		while parent[r] and parent[r] ~= r do
			parent[r] = parent[parent[r]] or parent[r]
			r = parent[r]
		end
		return r
	end
	local function union(a, b)
		local ra, rb = find(a), find(b)
		if ra ~= rb then
			parent[ra] = rb
		end
	end
	for _, r in graph do
		parent[r] = r
	end
	for _, r in graph do
		for _, q in near(r.x0 - tol, r.z0 - tol, r.x1 + tol, r.z1 + tol) do
			if q ~= r and q.inGraph then
				local gx, gy, gz = aabbGap(r, q)
				if gx <= tol and gy <= tol and gz <= tol then
					union(r, q)
				end
			end
		end
	end
	local grounded = {}
	for _, r in graph do
		local cx, cz = (r.x0 + r.x1) / 2, (r.z0 + r.z1) / 2
		if r.y0 <= Checks.GROUND_TOL and onMap(cx, cz) then
			grounded[find(r)] = true
		end
	end
	local comps = {}
	for _, r in graph do
		local root = find(r)
		if not grounded[root] then
			comps[root] = comps[root] or {}
			table.insert(comps[root], r)
		end
	end
	local floatCount, floatParts = 0, 0
	for _, members in comps do
		local report = {}
		for _, r in members do
			if not r.floatOk then
				table.insert(report, r)
			end
		end
		if #report > 0 then
			floatCount += 1
			floatParts += #report
			-- Bounds, lowest part, common ancestor.
			local x0, y0, z0, x1, y1, z1 = math.huge, math.huge, math.huge, -math.huge, -math.huge, -math.huge
			local lowest = report[1]
			local anyCollide = false
			for _, r in report do
				x0, y0, z0 = math.min(x0, r.x0), math.min(y0, r.y0), math.min(z0, r.z0)
				x1, y1, z1 = math.max(x1, r.x1), math.max(y1, r.y1), math.max(z1, r.z1)
				if r.y0 < lowest.y0 then
					lowest = r
				end
				anyCollide = anyCollide or r.collide
			end
			-- Highest surface under the lowest part within the footprint margin.
			local fp = Checks.FOOTPRINT
			local below = if onMap((lowest.x0 + lowest.x1) / 2, (lowest.z0 + lowest.z1) / 2) then 0 else -math.huge
			local belowName = if below == 0 then "Ground" else "nothing (off the map)"
			for _, q in near(lowest.x0 - fp, lowest.z0 - fp, lowest.x1 + fp, lowest.z1 + fp) do
				if q ~= lowest and q.inGraph and q.y1 <= lowest.y0 + 0.05 and q.y1 > below then
					if q.x1 >= lowest.x0 - fp and q.x0 <= lowest.x1 + fp and q.z1 >= lowest.z0 - fp and q.z0 <= lowest.z1 + fp then
						below = q.y1
						belowName = relPath(q.part, workspace)
					end
				end
			end
			local void = below == -math.huge
			local gap = if void then -1 else math.max(0, lowest.y0 - below)
			local names = {}
			local seenN = {}
			for _, r in report do
				if not seenN[r.name] and #names < 6 then
					seenN[r.name] = true
					table.insert(names, r.name)
				end
			end
			local where = relPath(lowest.part.Parent, workspace)
			local center = V((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)
			local size = math.max(x1 - x0, y1 - y0, z1 - z0)
			local sev = if anyCollide or size >= 3 then "P1" else "P2"
			local obby = false
			local allPlatform = true
			for _, r in report do
				if not (hasWord(r.name, Checks.OBBY_PART_WORDS) or hasWord(r.part.Parent.Name, Checks.OBBY_PART_WORDS)) then
					allPlatform = false
					break
				end
			end
			if allPlatform then
				local node = lowest.part.Parent
				while node and node ~= workspace do
					if hasWord(node.Name, Checks.OBBY_ROOT_WORDS) then
						obby = true
						break
					end
					node = node.Parent
				end
			end
			if obby then
				sev = "P3"
			end
			add({
				sev = sev,
				check = "floating",
				title = (if obby then "[obby platform: confirm intentional, then tag QAAllowFloat] " else "") .. string.format("%d part(s) floating %s", #report, if not void then string.format("%.1f studs above %s", gap, belowName) else "over the void (off the map)"),
				where = where,
				pos = center,
				detail = string.format("parts: %s; group bounds Y %.1f..%.1f, size %.1f; collidable: %s", table.concat(names, ", "), y0, y1, size, tostring(anyCollide)),
				hint = hint(lowest),
				key = string.format("floating|%s|%s|%d,%d", where, lowest.name, math.floor(center.X + 0.5), math.floor(center.Z + 0.5)),
			})
		end
	end
	stats.floatingGroups = floatCount
	stats.floatingParts = floatParts

	-- Hidden floating hit-boxes: invisible, collidable, not touching anything.
	-- (Already part of the graph above, reported as floating if not grounded.)

	-----------------------------------------------------------------------
	-- 1b. Off the map: visible parts whose footprint is outside the Ground.
	-----------------------------------------------------------------------
	for _, r in recs do
		if r.visible and r.part ~= ground and not r.rig and r.top.Name ~= "BrightvilleLife" then
			local cx, cz = (r.x0 + r.x1) / 2, (r.z0 + r.z1) / 2
			if not onMap(cx, cz) and r.y0 < 5 then
				add({ sev = "P3", check = "floating", title = "Part outside the 800x800 Ground (void below)", where = relPath(r.part, workspace), pos = V(cx, r.y0, cz), hint = hint(r) })
			end
		end
	end

	-----------------------------------------------------------------------
	-- 2. Buried.
	-----------------------------------------------------------------------
	local buriedFull, buriedSunk = 0, 0
	for _, r in recs do
		if r.part ~= ground and r.anchored and not r.rig and onMap((r.x0 + r.x1) / 2, (r.z0 + r.z1) / 2) then
			if r.y1 < -0.5 then
				buriedFull += 1
				add({
					sev = "P2",
					check = "buried",
					title = "Part completely under the ground (wasted part, invisible)",
					where = relPath(r.part, workspace),
					pos = r.cf.Position,
					detail = string.format("top at Y %.2f; size %s", r.y1, fmtV(r.size)),
					hint = hint(r),
				})
			elseif r.y0 < -0.5 and r.visible and not hasWord(r.name, Checks.BURIED_OK_WORDS) and not hasWord(r.part.Parent.Name, Checks.BURIED_OK_WORDS) then
				buriedSunk += 1
				add({
					sev = "P3",
					check = "buried",
					title = "Part sunk below ground level",
					where = relPath(r.part, workspace),
					pos = r.cf.Position,
					detail = string.format("bottom at Y %.2f (top %.2f)", r.y0, r.y1),
					hint = hint(r),
				})
			end
		end
	end
	stats.buriedFull = buriedFull
	stats.buriedSunk = buriedSunk

	-----------------------------------------------------------------------
	-- 3. Spawn / NPC / kiosk keep-clear zones.
	-----------------------------------------------------------------------
	local function obstaclesIn(zoneName, zoneCF, zoneSize, exclude, floorTop, sev)
		local zone = { cf = zoneCF, size = zoneSize }
		local zx0, zy0, zz0, zx1, zy1, zz1 = Engine.aabbOf(zoneCF, zoneSize)
		local zoneVol = zoneSize.X * zoneSize.Y * zoneSize.Z
		for _, q in near(zx0, zz0, zx1, zz1) do
			if q.collide and not q.rig and not (exclude and q.part:IsDescendantOf(exclude)) and q.part ~= exclude then
				if q.x1 > zx0 and q.x0 < zx1 and q.y1 > zy0 and q.y0 < zy1 and q.z1 > zz0 and q.z0 < zz1 then
					if q.y1 > floorTop + 0.6 then -- a step you can walk onto is fine
						local vol = overlapVolume(q, zone, 5)
						if vol >= 0.5 then
							add({
								sev = if vol >= 2 or vol / zoneVol > 0.05 then sev else "P3",
								check = "spawn_npc",
								title = string.format("Solid part blocks %s (%.1f stud^3 overlap)", zoneName, vol),
								where = relPath(q.part, workspace),
								pos = q.cf.Position,
								detail = string.format("part size %s, top Y %.1f, visible %s", fmtV(q.size), q.y1, tostring(q.visible)),
								hint = hint(q),
								key = "spawn_npc|" .. zoneName .. "|" .. relPath(q.part, workspace),
							})
						end
					end
				end
			end
		end
	end
	local spawn = workspace:FindFirstChildOfClass("SpawnLocation")
	if spawn then
		local s = spawn.Size
		local top = spawn.CFrame.Position.Y + s.Y / 2
		obstaclesIn("SpawnLocation", CF.new(spawn.CFrame.Position.X, top + 3.6, spawn.CFrame.Position.Z), V(s.X + 2, 7, s.Z + 2), spawn, top, "P0")
		stats.spawn = spawn.CFrame.Position
	else
		add({ sev = "P0", check = "spawn_npc", title = "No SpawnLocation in Workspace", where = "workspace" })
	end
	local npcFolder = workspace:FindFirstChild("HeroNPCs")
	local seenNpc = {}
	if npcFolder then
		for _, m in npcFolder:GetChildren() do
			local hrp = m:FindFirstChild("HumanoidRootPart")
			if hrp then
				local p = hrp.CFrame.Position
				seenNpc[m:GetAttribute("NpcId") or m.Name] = true
				local floorTop = ctx.layout and ctx.layout.FLOOR_Y or 0.2
				obstaclesIn("NPC " .. m.Name, CF.new(p.X, floorTop + 3.6, p.Z), V(4, 7, 4), m, floorTop, "P1")
			end
		end
	end
	if ctx.layout and ctx.layout.NPC then
		for id, spot in ctx.layout.NPC do
			if not seenNpc[id] then
				add({ sev = "P2", check = "spawn_npc", title = "Layout.NPC spot has no built NPC: " .. id, where = "HeroNPCs", pos = spot.pos, hint = Checks.locate(srcRoot, id, "Layout") })
			end
		end
	end
	-- Code kiosk: the model holding the "OpenCodes" ProximityPrompt.
	local kioskModel = nil
	for _, d in workspace:GetDescendants() do
		if d:IsA("ProximityPrompt") and d.Name == "OpenCodes" then
			local node = d.Parent
			while node and node.Parent ~= workspace and not (node:IsA("Model") and string.find(lower(node.Name), "kiosk")) do
				node = node.Parent
			end
			kioskModel = node
			break
		end
	end
	if ctx.layout and ctx.layout.Kiosk then
		local k = ctx.layout.Kiosk
		local excl = kioskModel
		if kioskModel and kioskModel:IsA("Model") then
			local cf, size = Engine.modelBounds(kioskModel)
			-- The walk-up area: kiosk footprint + 3 studs, above the floor.
			obstaclesIn("CodeKiosk", CF.new(cf.Position.X, 0.2 + 3.6, cf.Position.Z), V(size.X + 6, 7, size.Z + 6), excl, 0.2, "P1")
		else
			obstaclesIn("CodeKiosk", CF.new(k.X, 3.8, k.Z), V(6, 7, 6), nil, 0.2, "P1")
		end
		stats.kiosk = kioskModel and relPath(kioskModel, workspace) or "not found"
	end

	-- Solid-part bounds of each Decor item / City piece (for "boxed in" spot checks).
	ctx._propBoxes = {}
	for _, rootName in { "BrightvilleDecor", "BrightvilleCity" } do
		local root = workspace:FindFirstChild(rootName)
		for _, item in (root and root:GetChildren() or {}) do
			local units = if rootName == "BrightvilleCity" then item:GetChildren() else { item }
			for _, unit in units do
				if not Checks.DECOR_EFFECTS[unit.Name] then
					local box = nil
					local list = unit:GetDescendants()
					if unit:IsA("BasePart") then
						table.insert(list, unit)
					end
					for _, d in list do
						local r = byPart[d]
						if r and r.collide and r.visible then
							box = box or { x0 = math.huge, y0 = math.huge, z0 = math.huge, x1 = -math.huge, y1 = -math.huge, z1 = -math.huge, n = 0 }
							box.x0, box.y0, box.z0 = math.min(box.x0, r.x0), math.min(box.y0, r.y0), math.min(box.z0, r.z0)
							box.x1, box.y1, box.z1 = math.max(box.x1, r.x1), math.max(box.y1, r.y1), math.max(box.z1, r.z1)
							box.n += 1
						end
					end
					-- Only props built of 2+ solid pieces can box something in.
					if box and box.n >= 2 then
						box.name = relPath(unit, workspace)
						table.insert(ctx._propBoxes, box)
					end
				end
			end
		end
	end

	-- Townspeople (ghostly rigs, so not "solid") standing on a key spot still look wrong.
	do
		local keySpots = {}
		if spawn then
			table.insert(keySpots, { name = "SpawnLocation", pos = spawn.CFrame.Position, r = math.max(spawn.Size.X, spawn.Size.Z) / 2 + 0.5 })
		end
		for _, m in (npcFolder and npcFolder:GetChildren() or {}) do
			local hrp = m:FindFirstChild("HumanoidRootPart")
			if hrp then
				table.insert(keySpots, { name = "NPC " .. m.Name, pos = hrp.CFrame.Position, r = 2.5 })
			end
		end
		if ctx.layout and ctx.layout.Kiosk then
			table.insert(keySpots, { name = "CodeKiosk", pos = ctx.layout.Kiosk, r = 4 })
		end
		local lifeR = workspace:FindFirstChild("BrightvilleLife")
		local people = lifeR and lifeR:FindFirstChild("People")
		for _, m in (people and people:GetChildren() or {}) do
			local hrp = m:FindFirstChild("HumanoidRootPart")
			if hrp then
				local p = hrp.CFrame.Position
				for _, k in keySpots do
					local d = math.sqrt((p.X - k.pos.X) ^ 2 + (p.Z - k.pos.Z) ^ 2)
					if d < k.r then
						add({ sev = "P2", check = "spawn_npc", title = string.format("Townsperson %s starts %.1f studs from %s (overlapping it)", m.Name, d, k.name), where = relPath(m, workspace), pos = p, hint = Checks.locate(srcRoot, m.Name, "Life"), key = "spawn_npc|crowd|" .. m.Name .. "|" .. k.name })
					end
				end
			end
		end
	end

	-----------------------------------------------------------------------
	-- 4. Quest spots.
	-----------------------------------------------------------------------
	local spots = {}
	local qs = ctx.questSpots
	if qs then
		for i, p in qs.stars or {} do
			table.insert(spots, { label = "Cheer Star #" .. i, pos = p, hintName = "stars", idx = i })
		end
		for quest, list in qs.items or {} do
			for j, p in list do
				table.insert(spots, { label = string.format("Quest item %s #%d", quest, j), pos = p, hintName = quest, idx = j })
			end
		end
		for name, s in qs.secrets or {} do
			table.insert(spots, { label = "Secret " .. name, pos = s.position, hintName = name })
		end
	else
		add({ sev = "P1", check = "quest_spots", title = "QuestSpots module missing or failed to load", where = "ReplicatedStorage.Shared.QuestSpots" })
	end
	stats.questSpots = #spots
	local function qsLine(spot)
		-- Point at the entry: stars by order inside QuestSpots.stars, others by key.
		local files = loadSources(srcRoot)
		for _, f in files do
			if string.find(f.rel, "QuestSpots.luau", 1, true) then
				if spot.hintName == "stars" then
					local n, inBlock = 0, false
					for i, line in f.lines do
						if string.find(line, "^QuestSpots%.stars") then
							inBlock = true
						elseif inBlock and string.find(line, "^}") then
							break
						elseif inBlock and (string.find(line, "^%s+floorAt%(") or string.find(line, "^%s+stadiumRow%(") or string.find(line, "^%s+gym%(") or string.find(line, "^%s+ferris%(") or string.find(line, "^%s+Vector3%.new%(")) then
							n += 1
							if n == spot.idx then
								return f.rel .. ":" .. i
							end
						end
					end
				else
					for i, line in f.lines do
						if string.find(line, "^%s+" .. spot.hintName .. "%s*=") then
							return f.rel .. ":" .. (i + (spot.idx or 0))
						end
					end
				end
				return f.rel
			end
		end
		return "shared/QuestSpots.luau"
	end
	local downParams = { FilterDescendantsInstances = {}, FilterType = roblox.Enum.RaycastFilterType.Exclude, RespectCanCollide = true }
	local lifeRoot = workspace:FindFirstChild("BrightvilleLife")
	if lifeRoot then
		downParams.FilterDescendantsInstances = { lifeRoot }
	end
	for _, spot in spots do
		local p = spot.pos
		-- Inside a solid / hidden inside visible geometry.
		local insideSolid, insideVisual = nil, nil
		for _, q in near(p.X - 1, p.Z - 1, p.X + 1, p.Z + 1) do
			if not q.rig and q.top.Name ~= "BrightvilleLife" and q.part ~= ground and pointInRec(q, p, 0) then
				if q.collide then
					insideSolid = insideSolid or q
				elseif q.visible and q.size.X * q.size.Y * q.size.Z > 1 then
					insideVisual = insideVisual or q
				end
			end
		end
		if insideSolid then
			add({
				sev = "P0",
				check = "quest_spots",
				title = spot.label .. " is inside solid geometry",
				where = relPath(insideSolid.part, workspace),
				pos = p,
				detail = string.format("solid part size %s (visible %s)", fmtV(insideSolid.size), tostring(insideSolid.visible)),
				hint = qsLine(spot),
				key = "quest_spots|solid|" .. spot.label,
			})
		elseif insideVisual then
			add({
				sev = "P2",
				check = "quest_spots",
				title = spot.label .. " is hidden inside a visible (non-solid) part",
				where = relPath(insideVisual.part, workspace),
				pos = p,
				hint = qsLine(spot),
				key = "quest_spots|visual|" .. spot.label,
			})
		end
		if not insideSolid then
			for _, box in ctx._propBoxes or {} do
				if p.X > box.x0 + 0.3 and p.X < box.x1 - 0.3 and p.Z > box.z0 + 0.3 and p.Z < box.z1 - 0.3 and p.Y >= box.y0 - 0.5 and p.Y <= box.y1 + 0.5 then
					add({
						sev = "P2",
						check = "quest_spots",
						title = spot.label .. " is inside the footprint of " .. box.name .. " (between its solid parts: likely hidden or boxed in)",
						where = box.name,
						pos = p,
						detail = string.format("prop solid bounds X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f", box.x0, box.x1, box.y0, box.y1, box.z0, box.z1),
						hint = qsLine(spot),
						key = "quest_spots|footprint|" .. spot.label,
					})
					break
				end
			end
		end
		if p.Y < 0 or not onMap(p.X, p.Z) then
			add({ sev = "P0", check = "quest_spots", title = spot.label .. " is below the ground or off the map", where = "QuestSpots", pos = p, hint = qsLine(spot) })
		end
		-- Reachability: surface straight below.
		local hit = Engine.raycast(p, V(0, -200, 0), downParams)
		local surface = if hit then hit.Position.Y else 0
		local surfaceName = if hit then relPath(hit.Instance, workspace) else "Ground"
		local h = p.Y - surface
		spot.height = h
		if h > Checks.REACH_HEIGHT then
			local standable = nil
			for _, q in near(p.X - 6, p.Z - 6, p.X + 6, p.Z + 6) do
				if q.collide and not q.rig and q.y1 >= p.Y - 7.5 and q.y1 <= p.Y + 0.5 and q.size.X * q.size.Z >= 1 then
					local dx = math.max(0, q.x0 - p.X, p.X - q.x1)
					local dz = math.max(0, q.z0 - p.Z, p.Z - q.z1)
					if dx * dx + dz * dz <= 36 then
						standable = q
						break
					end
				end
			end
			if not standable then
				add({
					sev = "P0",
					check = "quest_spots",
					title = string.format("%s is %.1f studs above %s with nothing to stand on nearby", spot.label, h, surfaceName),
					where = "QuestSpots",
					pos = p,
					hint = qsLine(spot),
					key = "quest_spots|unreachable|" .. spot.label,
				})
			end
		end
	end
	ctx.spotsChecked = spots

	-----------------------------------------------------------------------
	-- 5. Placements: Decor / City / Life on roads, inside buildings, clipping.
	-----------------------------------------------------------------------
	local roads = {}
	local world = workspace:FindFirstChild("Brightville")
	for _, r in recs do
		if r.top == world and hasWord(r.name, Checks.ROAD_WORDS) and not hasWord(r.name, Checks.NOT_ROAD_WORDS) and r.y1 < 1.5 then
			table.insert(roads, r)
		end
	end
	stats.roadParts = #roads
	local function onRoad(x, z)
		for _, r in roads do
			if x >= r.x0 and x <= r.x1 and z >= r.z0 and z <= r.z1 then
				local l = r.cf:PointToObjectSpace(V(x, r.cf.Position.Y, z))
				if math.abs(l.X) <= r.size.X / 2 and math.abs(l.Z) <= r.size.Z / 2 then
					return r
				end
			end
		end
		return nil
	end
	local function onCrosswalk(x, z)
		local road = ctx.layout and ctx.layout.Road
		if road and math.abs(x) <= (road.crosswalkWidth or 10) / 2 + 1 then
			return true
		end
		local r = onRoad(x, z)
		return r ~= nil and string.find(lower(r.name), "crosswalk") ~= nil
	end
	-- Buildings: House / Shop models and the gym (footprint boxes).
	local buildings = {}
	if world then
		for _, d in world:GetDescendants() do
			if d:IsA("Model") and (d.Name == "House" or d.Name == "Shop" or d.Name == "SchoolGym" or string.find(d.Name, "Building") or string.find(d.Name, "Tower")) then
				local cf, size = Engine.modelBounds(d)
				table.insert(buildings, { model = d, x0 = cf.Position.X - size.X / 2 + 0.5, x1 = cf.Position.X + size.X / 2 - 0.5, z0 = cf.Position.Z - size.Z / 2 + 0.5, z1 = cf.Position.Z + size.Z / 2 - 0.5, y1 = cf.Position.Y + size.Y / 2 })
			end
		end
	end
	stats.buildings = #buildings
	local function inBuilding(x, z, y)
		for _, b in buildings do
			if x > b.x0 and x < b.x1 and z > b.z0 and z < b.z1 and y < b.y1 then
				return b
			end
		end
		return nil
	end

	-- Decor items.
	local decorRoot = workspace:FindFirstChild("BrightvilleDecor")
	local cityRoot = workspace:FindFirstChild("BrightvilleCity")
	local expanded = {}
	local plFile, plLines = placementLines(srcRoot)
	if ctx.decor and ctx.decor.PLACEMENTS then
		expanded = expandRows(ctx.decor.PLACEMENTS)
	end
	local function placementFor(x, z)
		local best, bestD = nil, 4
		for i, e in expanded do
			local at = e.p.at or e.p.from
			if at then
				local d = math.sqrt((at.X - x) ^ 2 + (at.Z - z) ^ 2)
				if d < bestD then
					best, bestD = e, d
				end
			end
		end
		if best then
			local line = plLines[best.src]
			local at = best.p.at or best.p.from
			return string.format("%s:%s PLACEMENTS[%d] %s%s at (%g, %g)", plFile, tostring(line or "?"), best.src, best.p.kind, if best.row then " (streetRow item)" else "", math.floor(at.X * 10 + 0.5) / 10, math.floor(at.Z * 10 + 0.5) / 10)
		end
		return plFile .. " (no PLACEMENTS entry within 4 studs)"
	end

	local function itemCheck(item, label, isDecor)
		local parts = {}
		local bottom = math.huge
		for _, d in item:GetDescendants() do
			local r = byPart[d]
			if r and (r.visible or r.collide) then
				table.insert(parts, r)
				bottom = math.min(bottom, r.y0)
			end
		end
		if item:IsA("BasePart") and byPart[item] then
			table.insert(parts, byPart[item])
			bottom = math.min(bottom, byPart[item].y0)
		end
		if #parts == 0 then
			return
		end
		local hintStr = nil
		local function getHint(x, z)
			if hintStr then
				return hintStr
			end
			if isDecor then
				hintStr = placementFor(x, z)
			else
				hintStr = hint(parts[1])
			end
			return hintStr
		end
		-- Feet = parts near the item's bottom.
		for _, r in parts do
			if r.y0 <= bottom + 0.75 then
				local cx, cz = r.cf.Position.X, r.cf.Position.Z
				local road = onRoad(cx, cz)
				if road then
					add({
						sev = "P1",
						check = "placements",
						title = label .. " stands on the road",
						where = relPath(item, workspace),
						pos = V(cx, r.y0, cz),
						detail = "foot part " .. r.name .. " on " .. relPath(road.part, workspace),
						hint = getHint(cx, cz),
						key = "placements|road|" .. relPath(item, workspace) .. string.format("|%d,%d", math.floor(cx + 0.5), math.floor(cz + 0.5)),
					})
					break
				end
				local b = inBuilding(cx, cz, r.y0 + 0.5)
				if b then
					add({
						sev = "P1",
						check = "placements",
						title = label .. " is inside a building footprint (" .. b.model.Name .. ")",
						where = relPath(item, workspace),
						pos = V(cx, r.y0, cz),
						detail = "building " .. relPath(b.model, workspace),
						hint = getHint(cx, cz),
						key = "placements|building|" .. relPath(item, workspace) .. string.format("|%d,%d", math.floor(cx + 0.5), math.floor(cz + 0.5)),
					})
					break
				end
			end
		end
	end
	-- Hover / sink: each item's lowest solid-or-visible part vs the surface right under it.
	local hoverParams = { FilterDescendantsInstances = {}, FilterType = roblox.Enum.RaycastFilterType.Exclude, RespectCanCollide = false }
	local function hoverCheck(item, label, hintFn)
		local low = nil
		local list = item:GetDescendants()
		if item:IsA("BasePart") then
			table.insert(list, item)
		end
		for _, d in list do
			local r = byPart[d]
			if r and (r.visible or r.collide) and r.anchored and not r.floatOk then
				if not low or r.y0 < low.y0 then
					low = r
				end
			end
		end
		if not low then
			return
		end
		local c = low.cf.Position
		local filter = { item }
		if lifeRoot then
			table.insert(filter, lifeRoot)
		end
		hoverParams.FilterDescendantsInstances = filter
		local hit = Engine.raycast(V(c.X, low.y0 + 1.2, c.Z), V(0, -60, 0), hoverParams)
		local surface = if hit then hit.Position.Y elseif onMap(c.X, c.Z) then 0 else nil
		if not surface then
			return
		end
		local gap = low.y0 - surface
		if gap > Checks.FLOAT_TOL then
			add({
				sev = if gap > 1.5 then "P1" else "P2",
				check = "floating",
				title = string.format("%s hovers %.1f studs above %s", label, gap, if hit then relPath(hit.Instance, workspace) else "Ground"),
				where = relPath(item, workspace),
				pos = V(c.X, low.y0, c.Z),
				detail = "lowest part " .. low.name,
				hint = hintFn(c.X, c.Z, low),
				key = "floating|hover|" .. relPath(item, workspace) .. string.format("|%d,%d", math.floor(c.X + 0.5), math.floor(c.Z + 0.5)),
			})
		end
	end
	if decorRoot then
		for _, item in decorRoot:GetChildren() do
			if not Checks.DECOR_EFFECTS[item.Name] and not floatOk(item) then
				hoverCheck(item, "Decor " .. item.Name, function(x, z)
					return placementFor(x, z)
				end)
			end
		end
	end
	if cityRoot then
		for _, item in cityRoot:GetChildren() do
			for _, sub in item:GetChildren() do
				if sub:IsA("Model") and not floatOk(sub) then
					hoverCheck(sub, "City " .. item.Name .. "." .. sub.Name, function(_, _, low)
						return hint(low)
					end)
				end
			end
		end
	end
	if decorRoot then
		for _, item in decorRoot:GetChildren() do
			if not Checks.DECOR_EFFECTS[item.Name] then
				itemCheck(item, "Decor " .. item.Name, true)
			end
		end
	end
	if lifeRoot then
		local people = lifeRoot:FindFirstChild("People")
		for _, m in (people and people:GetChildren() or {}) do
			local hrp = m:FindFirstChild("HumanoidRootPart")
			if hrp then
				local p = hrp.CFrame.Position
				local road = onRoad(p.X, p.Z)
				if road and not onCrosswalk(p.X, p.Z) then
					add({ sev = "P1", check = "placements", title = "Townsperson " .. m.Name .. " starts on the road", where = relPath(m, workspace), pos = p, hint = Checks.locate(srcRoot, m.Name, "Life") })
				end
				local b = inBuilding(p.X, p.Z, p.Y)
				if b and b.model.Name ~= "SchoolGym" then
					add({ sev = "P1", check = "placements", title = "Townsperson " .. m.Name .. " is inside " .. b.model.Name, where = relPath(m, workspace), pos = p, hint = Checks.locate(srcRoot, m.Name, "Life") })
				end
				-- Torso inside a solid part (not their own seat).
				for _, q in near(p.X - 1, p.Z - 1, p.X + 1, p.Z + 1) do
					if q.collide and not q.rig and q.top.Name ~= "BrightvilleLife" and q.part ~= ground and not q.part:IsA("Seat") and pointInRec(q, p, -0.2) then
						add({ sev = "P1", check = "placements", title = "Townsperson " .. m.Name .. " stands inside a solid part", where = relPath(q.part, workspace), pos = p, hint = Checks.locate(srcRoot, m.Name, "Life"), key = "placements|personInSolid|" .. m.Name })
						break
					end
				end
			end
		end
		local props = lifeRoot:FindFirstChild("Props")
		for _, item in (props and props:GetChildren() or {}) do
			itemCheck(item, "Life prop " .. item.Name, false)
		end
		local traffic = lifeRoot:FindFirstChild("Traffic")
		for _, v in (traffic and traffic:GetChildren() or {}) do
			local cf = Engine.modelBounds(v)
			local p = cf.Position
			if not onRoad(p.X, p.Z) and onMap(p.X, p.Z) then
				add({ sev = "P2", check = "placements", title = "Vehicle " .. v.Name .. " is off the road", where = relPath(v, workspace), pos = p, hint = Checks.locate(srcRoot, v.Name, "Life") })
			end
		end
	end
	if cityRoot then
		for _, item in cityRoot:GetChildren() do
			for _, sub in item:GetChildren() do
				if sub:IsA("Model") or sub:IsA("BasePart") then
					-- Gym pieces (Hoops, Rooftop) live in the gym on purpose.
					if not (item.Name == "Hoops" or item.Name == "RooftopAndSlide") then
						itemCheck(sub, "City " .. item.Name .. "." .. sub.Name, false)
					end
				end
			end
		end
	end

	-- Clipping between separately-built pieces (Decor items, City pieces, NPCs
	-- vs the WorldBuilder world and each other).
	local clipCount = 0
	local reportedPair = {}
	local function floorLike(r)
		return r.y1 <= 1.3 and r.size.Y <= 1.6
	end
	for _, a in recs do
		local tn = a.top.Name
		if (tn == "BrightvilleDecor" or tn == "BrightvilleCity" or tn == "HeroNPCs" or tn == "HeroPark" or (tn == "BrightvilleLife" and a.owner.Parent and a.owner.Parent.Name == "Props")) and (a.collide or a.visible) and not a.rig and not floorLike(a) and not Checks.DECOR_EFFECTS[a.owner.Name] then
			for _, b in near(a.x0, a.z0, a.x1, a.z1) do
				if b ~= a and b.owner ~= a.owner and b.part ~= ground and not b.rig and b.top.Name ~= "BrightvilleLife" and (b.collide or b.visible) and not floorLike(b) and not Checks.DECOR_EFFECTS[b.owner.Name] then
					-- Each unordered pair once; skip Decor-vs-Decor when b sorts first.
					if b.x1 > a.x0 and b.x0 < a.x1 and b.y1 > a.y0 and b.y0 < a.y1 and b.z1 > a.z0 and b.z0 < a.z1 then
						-- An invisible collider wrapping non-solid decoration is a deliberate pattern.
						local colliderPattern = (not a.visible and not b.collide) or (not b.visible and not a.collide) or (not a.visible and not b.visible)
						if (a.collide or b.collide) and not colliderPattern then
							local pairKey = a.owner:GetFullName() .. "|" .. b.owner:GetFullName()
							local rev = b.owner:GetFullName() .. "|" .. a.owner:GetFullName()
							if not reportedPair[pairKey] and not reportedPair[rev] then
								local va = a.size.X * a.size.Y * a.size.Z
								local vb = b.size.X * b.size.Y * b.size.Z
								local small, big = a, b
								if vb < va then
									small, big = b, a
								end
								local vol = overlapVolume(small, big, 4)
								local smallVol = small.size.X * small.size.Y * small.size.Z
								if vol >= 1.0 or (smallVol > 0.2 and vol / smallVol >= 0.5) then
									reportedPair[pairKey] = true
									clipCount += 1
									local both = a.collide and b.collide
									local isDecor = a.top.Name == "BrightvilleDecor"
									local p = small.cf.Position
									add({
										sev = if both and vol >= 4 and a.top ~= b.top then "P1" else "P2",
										check = "placements",
										title = string.format("%s clips into %s (%.1f stud^3)", relPath(a.owner, workspace), relPath(b.part, workspace), vol),
										where = relPath(a.part, workspace),
										pos = p,
										detail = string.format("%s vs %s; both solid: %s", a.name, b.name, tostring(both)),
										hint = if isDecor then placementFor(a.owner:IsA("Model") and Engine.modelBounds(a.owner).Position.X or p.X, a.owner:IsA("Model") and Engine.modelBounds(a.owner).Position.Z or p.Z) else hint(a),
										key = "placements|clip|" .. relPath(a.owner, workspace) .. "|" .. relPath(b.owner, workspace) .. string.format("|%d,%d", math.floor(p.X + 0.5), math.floor(p.Z + 0.5)),
									})
								end
							end
						end
					end
				end
			end
		end
	end
	stats.clips = clipCount

	return findings, stats
end

-- Life people sampled on the road while the clock runs (call repeatedly).
function Checks.sampleRoad(ctx, acc)
	local workspace = ctx.workspace
	local life = workspace:FindFirstChild("BrightvilleLife")
	if not life or not ctx.layout or not ctx.layout.Road then
		return
	end
	local road = ctx.layout.Road
	local zMin, zMax = road.z - road.width / 2, road.z + road.width / 2
	for _, folderName in { "People", "Parade" } do
		local f = life:FindFirstChild(folderName)
		for _, m in (f and f:GetChildren() or {}) do
			local hrp = m:FindFirstChild("HumanoidRootPart")
			if hrp then
				local p = hrp.CFrame.Position
				acc.samples = (acc.samples or 0) + 1
				if p.Z > zMin and p.Z < zMax and math.abs(p.X) > (road.crosswalkWidth or 10) / 2 + 1 and folderName ~= "Parade" then
					acc.hits = acc.hits or {}
					acc.hits[m.Name] = acc.hits[m.Name] or p
				end
			end
		end
	end
end

return Checks
