--[[
	probe.luau - list every part near a point in the headless-built place
	(handy for checking a finding before fixing it).

	  lune run tests/probe.luau -- <place.rbxl> <x> <y> <z> [radius=4]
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
local x, y, z, r = tonumber(a[2]), tonumber(a[3]), tonumber(a[4]), tonumber(a[5] or "4")
Build.run(game, {
	simSeconds = 0,
	afterBuild = function(ctx)
		for _, d in ctx.workspace:GetDescendants() do
			if d:IsA("BasePart") and d.ClassName ~= "Terrain" then
				local x0, y0, z0, x1, y1, z1 = Engine.aabbOf(d.CFrame, d.Size)
				if x1 > x - r and x0 < x + r and z1 > z - r and z0 < z + r and y1 > y - r and y0 < y + r then
					print(string.format("%-64s collide=%-5s transp=%.2f  X %.1f..%.1f  Y %.1f..%.1f  Z %.1f..%.1f", d:GetFullName(), tostring(d.CanCollide), d.Transparency, x0, x1, y0, y1, z0, z1))
				end
			end
		end
	end,
})
process.exit(0)
