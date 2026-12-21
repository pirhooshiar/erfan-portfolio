--[[
	LilyHop
	-------
	Lily-pad Hop: a shallow pond (ankle deep, you can walk in it) with a
	trail of lily pads from the dock to a little island with a gold flag.

	  * Stand on the dock: "Ready!". Hop onto the first pad and the timer
	    starts. Touch the water and it's a splash: walk back to the dock and
	    try again (no damage, nothing lost).
	  * Land on the island to finish: your time, your best time this visit,
	    and +5 Glow (once every 5 minutes; GlowService's hourly cap applies).
	  * Everything is judged from the server's view of where you are.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.Parent.city.CityParts)
local GroveLayout = require(script.Parent.GroveLayout)

local C = Layout.Colors
local part, trim, standing = CityParts.part, CityParts.trim, CityParts.standing
local H = GroveLayout.Hop

local LilyHop = {}

LilyHop.REWARD = 5
LilyHop.REWARD_EVERY = 300
LilyHop.MAX_RUN = 120

local PAD = Color3.fromRGB(72, 176, 84)
local PAD_LIGHT = Color3.fromRGB(110, 200, 96)
local FLOWER = Color3.fromRGB(255, 140, 190)

function LilyHop.build(parent: Instance): Model
	local m = CityParts.model(parent, "LilyHop")
	local p = H.pond
	local wt = H.waterTop
	local px0, px1, pz0, pz1 = p[1], p[2], p[3], p[4]

	local water = part(
		m,
		"PondWater",
		Vector3.new(px1 - px0, wt, pz1 - pz0),
		CFrame.new((px0 + px1) / 2, wt / 2, (pz0 + pz1) / 2),
		C.Water,
		{ transparency = 0.1 }
	)
	water.Reflectance = 0.05

	-- Curb around the pond (the dock fills the gap on the east side).
	local d = H.dock
	local curbH = 1
	local function curb(xa: number, xb: number, za: number, zb: number)
		standing(m, "PondCurb", Vector3.new(xb - xa, curbH, zb - za), (xa + xb) / 2, 0, (za + zb) / 2, C.Paving)
	end
	curb(px0 - 1, px1 + 1, pz0 - 1, pz0) -- north
	curb(px0 - 1, px1 + 1, pz1, pz1 + 1) -- south
	curb(px0 - 1, px0, pz0, pz1) -- west
	curb(px1, px1 + 1, pz0, d[3]) -- east, north of the dock
	curb(px1, px1 + 1, d[4], pz1) -- east, south of the dock

	-- Dock (start) with a step up from the walk.
	standing(
		m,
		"Dock",
		Vector3.new(d[2] - d[1], H.dockTop, d[4] - d[3]),
		(d[1] + d[2]) / 2,
		0,
		(d[3] + d[4]) / 2,
		C.Wood
	)
	part(
		m,
		"DockStep",
		Vector3.new(1.6, 0.75, 6),
		CFrame.new(d[2] + 0.8, GroveLayout.WALK_TOP + 0.375, (d[3] + d[4]) / 2),
		C.Wood
	)
	part(
		m,
		"DockEdgeGlow",
		Vector3.new(0.4, 0.12, d[4] - d[3]),
		CFrame.new(d[1] + 0.2, H.dockTop + 0.06, (d[3] + d[4]) / 2),
		C.Gold,
		trim(Enum.Material.Neon)
	)

	-- Sign north of the dock, facing it.
	local sx, sz = (d[1] + d[2]) / 2, d[3] - 1
	for _, dx in { -3.5, 3.5 } do
		standing(m, "SignPost", Vector3.new(0.8, 9, 0.8), sx + dx, 0, sz, C.Wood)
	end
	local sign = part(m, "HopSign", Vector3.new(8.6, 2.6, 0.5), CFrame.new(sx, 7.6, sz), C.Dark)
	CityParts.sign(sign, Enum.NormalId.Back, "LILY-PAD HOP", C.Gold)
	CityParts.sign(sign, Enum.NormalId.Front, "HOP TO THE ISLAND", C.Gold)

	-- Lily pads: a stem on the pond floor and a round pad on top.
	for i, pad in H.pads do
		local x, z, dia = pad[1], pad[2], pad[3]
		CityParts.pillar(m, "PadStem", 1.4, H.padTop - 0.6 - wt, x, wt, z, Color3.fromRGB(58, 140, 70))
		CityParts.disc(m, "LilyPad", dia, 0.6, x, H.padTop, z, if i % 2 == 0 then PAD_LIGHT else PAD)
		if i % 2 == 0 then
			part(
				m,
				"LilyFlower",
				Vector3.new(0.9, 0.9, 0.9),
				CFrame.new(x + dia / 2 - 0.8, H.padTop + 0.3, z),
				FLOWER,
				{ shape = Enum.PartType.Ball, material = Enum.Material.Neon, canCollide = false, castShadow = false }
			)
		end
	end

	-- Finish island with a gold flag.
	local isl = H.island
	local ix, iz = (isl[1] + isl[2]) / 2, (isl[3] + isl[4]) / 2
	part(
		m,
		"Island",
		Vector3.new(isl[2] - isl[1], H.islandTop - wt, isl[4] - isl[3]),
		CFrame.new(ix, (H.islandTop + wt) / 2, iz),
		C.Paving
	)
	CityParts.disc(m, "GoalRing", 5, 0.1, ix, H.islandTop + 0.1, iz, C.Gold, trim(Enum.Material.Neon))
	CityParts.pillar(m, "FlagPole", 0.4, 9, isl[1] + 1, H.islandTop, isl[3] + 1, C.White)
	part(
		m,
		"FinishFlag",
		Vector3.new(0.2, 2, 3),
		CFrame.new(isl[1] + 1, H.islandTop + 8, isl[3] + 2.6),
		C.Gold,
		trim(Enum.Material.Neon)
	)
	return m
end

---------------------------------------------------------------------------
-- Runtime
---------------------------------------------------------------------------

export type Context = {
	fire: (Player, string, any?) -> (),
	grant: (Player, number, string) -> number,
	now: () -> number,
}

type Run = { state: string, startedAt: number, best: number?, lastReward: number? }
local runs: { [Player]: Run } = {}
local ctxRef: Context? = nil

function LilyHop.start(ctx: Context)
	ctxRef = ctx
	Players.PlayerRemoving:Connect(function(player)
		runs[player] = nil
	end)
end

function LilyHop.update(player: Player, pos: Vector3)
	local ctx = ctxRef
	if not ctx then
		return
	end
	local x, y, z = pos.X, pos.Y, pos.Z
	local onDock = GroveLayout.inRect(H.dock, x, z, 0.3) and y > H.dockTop + 1 and y < H.dockTop + 12
	local inPond = GroveLayout.inRect(H.pond, x, z)
	local onIsland = GroveLayout.inRect(H.island, x, z, 0.3) and y > H.islandTop + 1.5
	local wet = inPond and not onIsland and y < H.splashY

	local run = runs[player]
	if not run then
		if not onDock then
			return
		end
		run = { state = "idle", startedAt = 0, best = nil, lastReward = nil }
		runs[player] = run
	end
	local r = run :: Run
	local now = ctx.now()

	if r.state == "idle" then
		if onDock then
			r.state = "ready"
			ctx.fire(player, "hopReady")
		end
	elseif r.state == "ready" then
		if onDock then
			return
		elseif wet then
			r.state = "idle"
			ctx.fire(player, "hopSplash")
		elseif inPond then
			r.state = "running"
			r.startedAt = now
			ctx.fire(player, "hopStart")
		else
			r.state = "idle"
			ctx.fire(player, "hopCancel")
		end
	elseif r.state == "running" then
		if onIsland then
			r.state = "idle"
			local time = now - r.startedAt
			local isBest = r.best == nil or time < (r.best :: number)
			if isBest then
				r.best = time
			end
			local glow = 0
			local waitLeft = 0
			if r.lastReward == nil or now - (r.lastReward :: number) >= LilyHop.REWARD_EVERY then
				r.lastReward = now
				glow = ctx.grant(player, LilyHop.REWARD, "Lily-pad Hop")
			else
				waitLeft = LilyHop.REWARD_EVERY - (now - (r.lastReward :: number))
			end
			ctx.fire(player, "hopDone", { time = time, best = r.best, newBest = isBest, glow = glow, wait = waitLeft })
		elseif wet then
			r.state = "idle"
			ctx.fire(player, "hopSplash")
		elseif onDock then
			r.state = "ready"
			ctx.fire(player, "hopReady")
		elseif not GroveLayout.inRect(H.pond, x, z, 1) or now - r.startedAt > LilyHop.MAX_RUN then
			r.state = "idle"
			ctx.fire(player, "hopCancel")
		end
	end
end

return LilyHop
