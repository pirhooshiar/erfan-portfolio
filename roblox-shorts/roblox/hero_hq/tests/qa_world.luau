--[[
	qa_world.luau - headless QA for Blokko Hero HQ.

	Usage (normally via tests/run_qa.sh):
	  lune run tests/qa_world.luau -- --place build.rbxl --src <project>/src \
	      [--label wt] [--out tests/out] [--baseline tests/out/head.json] \
	      [--sim 20] [--echo] [--no-fail]

	Writes <out>/<label>.md (readable) and <out>/<label>.json (for --baseline diffs).
	Exit code: 1 if any P0 finding (or a build step crashed), else 0.
]]

local fs = require("@lune/fs")
local process = require("@lune/process")
local serde = require("@lune/serde")

local Engine = require("./lib/engine")
local Build = require("./lib/build")
local Checks = require("./lib/checks")

-- Args --------------------------------------------------------------------
local args = {}
do
	local i = 1
	local a = process.args
	while i <= #a do
		local k = a[i]
		if k == "--" then
			i += 1
		elseif k == "--echo" or k == "--no-fail" then
			args[string.sub(k, 3)] = true
			i += 1
		elseif string.sub(k, 1, 2) == "--" then
			args[string.sub(k, 3)] = a[i + 1]
			i += 2
		else
			i += 1
		end
	end
end
assert(args.place, "--place <file.rbxl> is required")
local srcRoot = args.src or "src"
local label = args.label or "run"
local outDir = args.out or "tests/out"
local simSeconds = tonumber(args.sim or "20") or 20
Engine.SPEED = tonumber(args.speed or "20") or 20
Engine.echo = args.echo == true
if not fs.isDir(outDir) then
	fs.writeDir(outDir)
end

-- Build + check ---------------------------------------------------------------
local game = Engine.loadPlace(args.place)
local findings, stats, ctxSaved = nil, nil, nil
local roadAcc = {}
local buildOut = Build.run(game, {
	simSeconds = simSeconds,
	afterBuild = function(ctx)
		ctx.srcRoot = srcRoot
		ctxSaved = ctx
		local ok, err = pcall(function()
			findings, stats = Checks.run(ctx)
		end)
		if not ok then
			error("checks crashed: " .. tostring(err))
		end
	end,
	onTick = function(ctx)
		pcall(Checks.sampleRoad, ctx, roadAcc)
		pcall(function()
			local c = game:GetService("Lighting").ClockTime
			roadAcc.clockMin = math.min(roadAcc.clockMin or 99, c)
			roadAcc.clockMax = math.max(roadAcc.clockMax or -1, c)
			local life = ctx.workspace:FindFirstChild("BrightvilleLife")
			local ev = life and life:GetAttribute("Event")
			if ev and ev ~= "" then
				roadAcc.events = roadAcc.events or {}
				roadAcc.events[ev] = true
			end
		end)
	end,
})

-- Runtime log -> findings ---------------------------------------------------
local grouped = {}
local order = {}
for _, l in Engine.log do
	if l.level ~= "print" then
		local firstLine = string.match(l.text, "^[^\n]*") or l.text
		local k = l.level .. "|" .. l.step .. "|" .. firstLine
		if not grouped[k] then
			grouped[k] = { level = l.level, step = l.step, text = l.text, first = firstLine, n = 0 }
			table.insert(order, k)
		end
		grouped[k].n += 1
	end
end
for _, k in order do
	local g = grouped[k]
	local harness = string.find(g.text, "headless", 1, true) ~= nil
	local sev = if g.level == "error" then "P0" elseif string.find(string.lower(g.first), "fail") then "P1" else "P2"
	if harness then
		sev = "P3"
	end
	-- Pull the first "[string \"...\"]:line" location out of the message.
	local loc = string.match(g.text, '%[string "([^"]+)"%]:(%d+)')
	local locLine = string.match(g.text, '%[string "[^"]+"%]:(%d+)')
	local hint = if loc then loc .. ":" .. tostring(locLine) else nil
	table.insert(findings, {
		sev = sev,
		check = "runtime",
		title = string.format("%s during %s%s: %s", g.level, g.step, if g.n > 1 then string.format(" (x%d)", g.n) else "", string.sub(g.first, 1, 220)),
		where = g.step,
		detail = string.sub(g.text, 1, 900),
		hint = hint,
		key = "runtime|" .. g.level .. "|" .. g.step .. "|" .. string.gsub(string.sub(g.first, 1, 160), "%d+%.?%d*", "#"),
	})
end
for _, s in buildOut.steps do
	if s.ran and not s.ok then
		table.insert(findings, { sev = "P0", check = "runtime", title = "Build step crashed: " .. s.name, where = s.name, detail = s.err, key = "runtime|crash|" .. s.name })
	end
end
if roadAcc.hits then
	for name, p in roadAcc.hits do
		table.insert(findings, {
			sev = "P2",
			check = "placements",
			title = "Townsperson " .. name .. " walked onto the road (off the crosswalk) during the simulation",
			where = "BrightvilleLife." .. name,
			pos = p,
			detail = "teleport-walk simulation; MoveTo targets only, no physics",
			hint = Checks.locate(srcRoot, name, "Life"),
			key = "placements|walkroad|" .. name,
		})
	end
end

-- Every src file must compile (covers client scripts and services the harness doesn't run).
local luau = require("@lune/luau")
local compiled, compileFails = 0, 0
local function walkCompile(dir)
	local okDir, entries = pcall(fs.readDir, dir)
	if not okDir then
		return
	end
	for _, name in entries do
		local p = dir .. "/" .. name
		if fs.isDir(p) then
			walkCompile(p)
		elseif string.match(name, "%.luau$") or string.match(name, "%.lua$") then
			compiled += 1
			local okC, errC = pcall(luau.compile, fs.readFile(p))
			if not okC then
				compileFails += 1
				table.insert(findings, { sev = "P0", check = "runtime", title = "Syntax error: " .. string.sub(tostring(errC), 1, 200), where = p, hint = p, key = "runtime|compile|" .. name })
			end
		end
	end
end
walkCompile(srcRoot)

-- Coverage: which Main.server.luau steps did we run? --------------------------
local mainSteps = {}
local okMain, mainSrc = pcall(fs.readFile, srcRoot .. "/server/Main.server.luau")
if okMain then
	for name in string.gmatch(mainSrc, 'step%("([%w%._]+)"') do
		table.insert(mainSteps, name)
	end
end
local ran = {}
for _, s in buildOut.steps do
	if s.ran then
		ran[s.name] = true
		ran[string.match(s.name, "^[^%.]+")] = true
	end
end
-- Optional build modules the harness found but Main.server.luau never calls.
local WIRING = {
	{ step = "City.build", word = "City", file = "src/server/city/City.luau", how = 'step("City", City.build) after Decor and step("CityInit", City.init) after QuestService (see City.luau header)' },
	{ step = "HeroPark", word = "HeroPark", file = "src/server/world/HeroPark.luau", how = 'step("HeroPark", require(script.Parent.world.HeroPark).init) after QuestService (see HeroPark.luau header)' },
}
for _, wdef in WIRING do
	local present = false
	for _, s in buildOut.steps do
		if s.name == wdef.step and s.ran then
			present = true
		end
	end
	if present and okMain and not string.find(mainSrc, wdef.word, 1, true) then
		table.insert(findings, {
			sev = "P1",
			check = "runtime",
			title = wdef.file .. " exists but Main.server.luau never calls it: it will NOT appear in the live game",
			where = "server/Main.server.luau",
			hint = "server/Main.server.luau: add " .. wdef.how,
			key = "runtime|not-wired|" .. wdef.word,
		})
	end
end

-- Baseline diff ---------------------------------------------------------------
local baselineKeys = nil
if args.baseline and fs.isFile(args.baseline) then
	local okB, data = pcall(function()
		return serde.decode("json", fs.readFile(args.baseline))
	end)
	if okB and data and data.findings then
		baselineKeys = {}
		for _, f in data.findings do
			baselineKeys[f.key] = true
		end
	end
end

-- Sort ------------------------------------------------------------------------
local SEV = { P0 = 0, P1 = 1, P2 = 2, P3 = 3 }
local CHECK_ORDER = { runtime = 0, quest_spots = 1, spawn_npc = 2, placements = 3, floating = 4, buried = 5, totals = 6 }
table.sort(findings, function(a, b)
	if SEV[a.sev] ~= SEV[b.sev] then
		return SEV[a.sev] < SEV[b.sev]
	end
	if (CHECK_ORDER[a.check] or 9) ~= (CHECK_ORDER[b.check] or 9) then
		return (CHECK_ORDER[a.check] or 9) < (CHECK_ORDER[b.check] or 9)
	end
	return (a.title or "") < (b.title or "")
end)
local counts = { P0 = 0, P1 = 0, P2 = 0, P3 = 0 }
local newCount = 0
for _, f in findings do
	counts[f.sev] += 1
	if baselineKeys then
		f.new = not baselineKeys[f.key]
		if f.new then
			newCount += 1
		end
	end
end

-- Markdown --------------------------------------------------------------------
local md = {}
local function w(s)
	table.insert(md, s)
end
local fmtV = Checks.fmtV
w("# Hero HQ headless QA: " .. label)
w("")
w(string.format("Place: `%s`  ", args.place))
w(string.format("Source: `%s`  ", srcRoot))
w(string.format("Simulated: %d fake seconds  ", simSeconds))
w(string.format("Compiled: %d src files, %d syntax errors  ", compiled, compileFails))
w(string.format("**Result: %d P0, %d P1, %d P2, %d P3**%s", counts.P0, counts.P1, counts.P2, counts.P3, if baselineKeys then string.format(" (%d new vs baseline)", newCount) else ""))
w("")
w("## Build steps")
w("")
w("| step | ran | ok | note |")
w("|---|---|---|---|")
for _, s in buildOut.steps do
	w(string.format("| %s | %s | %s | %s |", s.name, tostring(s.ran), tostring(s.ok), string.gsub(string.sub(s.err or s.note or "", 1, 120), "\n", " ")))
end
local notRun = {}
for _, n in mainSteps do
	if not ran[n] then
		table.insert(notRun, n)
	end
end
w("")
w("Main.server.luau steps NOT exercised by the harness: " .. (if #notRun > 0 then table.concat(notRun, ", ") else "none"))
w("")
w("## Part counts")
w("")
w(string.format("Total BaseParts in Workspace: **%d** (budget %d)%s", stats.parts, Checks.PART_BUDGET, if stats.parts > Checks.PART_BUDGET then " - OVER BUDGET" else ""))
w("")
w("| top-level | parts |")
w("|---|---|")
local tops = {}
for k, v in stats.perTop do
	table.insert(tops, { k, v })
end
table.sort(tops, function(a, b)
	return a[2] > b[2]
end)
for _, t in tops do
	w(string.format("| %s | %d |", t[1], t[2]))
end
w("")
w("<details><summary>Second level</summary>")
w("")
w("| model | parts |")
w("|---|---|")
local secs = {}
for k, v in stats.perSecond do
	table.insert(secs, { k, v })
end
table.sort(secs, function(a, b)
	return a[2] > b[2]
end)
for _, t in secs do
	w(string.format("| %s | %d |", t[1], t[2]))
end
w("")
w("</details>")
w("")
w("## Findings")
w("")
w("| # | sev | check | finding | where | pos | source | detail |")
w("|---|---|---|---|---|---|---|---|")
for i, f in findings do
	local detail = string.gsub(string.gsub(string.sub(f.detail or "", 1, 300), "\n", " "), "|", "/")
	w(string.format(
		"| %d | %s%s | %s | %s | %s | %s | %s | %s |",
		i,
		f.sev,
		if f.new then " NEW" else "",
		f.check,
		string.gsub(f.title or "", "|", "/"),
		f.where or "",
		fmtV(f.pos),
		f.hint or "",
		detail
	))
end
w("")
w("## Quest spots (height above the surface straight below)")
w("")
w("| spot | position | height |")
w("|---|---|---|")
for _, s in (ctxSaved and ctxSaved.spotsChecked or {}) do
	w(string.format("| %s | %s | %.1f |", s.label, fmtV(s.pos), s.height or -1))
end
w("")
w(string.format("Stats: floating groups %d (%d parts), fully buried %d, sunk %d, clipping pairs %d, road parts %d, buildings %d, kiosk %s, people road samples %d", stats.floatingGroups, stats.floatingParts, stats.buriedFull, stats.buriedSunk, stats.clips, stats.roadParts, stats.buildings, tostring(stats.kiosk), roadAcc.samples or 0))
w("")
local evs = {}
for e in roadAcc.events or {} do
	table.insert(evs, e)
end
table.sort(evs)
w(string.format("Simulation coverage: Lighting.ClockTime %.1f..%.1f; Life events seen: %s", roadAcc.clockMin or -1, roadAcc.clockMax or -1, if #evs > 0 then table.concat(evs, ", ") else "none"))
w("")
w("Harness limits: parts are treated as boxes; no physics, rendering or lighting; people walk by teleport; DataService/Pets/Codes/Glow/Film services are not run. See tests/README.md.")
fs.writeFile(outDir .. "/" .. label .. ".md", table.concat(md, "\n") .. "\n")

-- JSON ------------------------------------------------------------------------
local jf = {}
for _, f in findings do
	table.insert(jf, {
		key = f.key,
		sev = f.sev,
		check = f.check,
		title = f.title,
		where = f.where,
		pos = f.pos and { f.pos.X, f.pos.Y, f.pos.Z } or nil,
		hint = f.hint,
		detail = f.detail,
		new = f.new,
	})
end
fs.writeFile(outDir .. "/" .. label .. ".json", serde.encode("json", {
	label = label,
	counts = counts,
	parts = stats.parts,
	perTop = stats.perTop,
	findings = jf,
}, true))

-- Console summary -------------------------------------------------------------
print(string.format("[QA %s] parts=%d  P0=%d P1=%d P2=%d P3=%d%s", label, stats.parts, counts.P0, counts.P1, counts.P2, counts.P3, if baselineKeys then string.format("  new=%d", newCount) else ""))
for _, f in findings do
	if f.sev == "P0" or f.sev == "P1" then
		print(string.format("  %s%s %-11s %s @ %s [%s]", f.sev, if f.new then "*" else " ", f.check, string.sub(f.title, 1, 140), fmtV(f.pos), f.hint or ""))
	end
end
print("[QA] report: " .. outDir .. "/" .. label .. ".md")
local crashed = false
for _, s in buildOut.steps do
	if s.ran and not s.ok then
		crashed = true
	end
end
process.exit(if (counts.P0 > 0 or crashed) and not args["no-fail"] then 1 else 0)
