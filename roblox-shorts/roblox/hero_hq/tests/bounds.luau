--[[
	bounds.luau - print the X/Z footprint (and top Y) of every model two levels
	under Workspace in the headless-built place. Handy for finding free land.

	  lune run tests/bounds.luau -- <place.rbxl>
]]
local process = require("@lune/process")
local Engine = require("./lib/engine")
local Build = require("./lib/build")

local a = {}
for _, v in process.args do
	if v ~= "--" then
		table.insert(a, v)
	end
end
local game = Engine.loadPlace(a[1])
Build.run(game, {
	simSeconds = 0,
	afterBuild = function(ctx)
		local function report(m: Instance, depth: number)
			local x0, y0, z0, x1, y1, z1 = math.huge, math.huge, math.huge, -math.huge, -math.huge, -math.huge
			local n = 0
			for _, d in m:GetDescendants() do
				if d:IsA("BasePart") and d.ClassName ~= "Terrain" then
					local a0, b0, c0, a1, b1, c1 = Engine.aabbOf(d.CFrame, d.Size)
					x0, y0, z0 = math.min(x0, a0), math.min(y0, b0), math.min(z0, c0)
					x1, y1, z1 = math.max(x1, a1), math.max(y1, b1), math.max(z1, c1)
					n += 1
				end
			end
			if n > 0 then
				print(
					string.format(
						"%-48s n=%-4d X %7.1f..%-7.1f Z %7.1f..%-7.1f Ytop %.1f",
						m:GetFullName(),
						n,
						x0,
						x1,
						z0,
						z1,
						y1
					)
				)
			end
			if depth < 2 then
				for _, c in m:GetChildren() do
					if c:IsA("Model") or c:IsA("Folder") then
						report(c, depth + 1)
					end
				end
			end
		end
		for _, c in ctx.workspace:GetChildren() do
			if c:IsA("Model") or c:IsA("Folder") then
				report(c, 1)
			end
		end
	end,
})
process.exit(0)
