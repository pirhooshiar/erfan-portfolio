--[[
	HedgeMaze
	---------
	A 9 x 9 hedge maze (9-stud hedges, too tall to jump) with a glowing
	trophy in a clearing in the middle. The gate is in the south wall.

	  * Your "Maze time" starts when you walk in (server sees you inside the
	    maze) and stops when you reach the trophy. The client shows a running
	    timer; the server's time is the one that counts.
	  * Reaching the trophy gives +15 Glow once every 10 minutes per player
	    (GlowService's hourly cap also applies). Your best time this visit is
	    remembered for the session.
	  * Leaving the maze resets the timer for next time.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.Parent.city.CityParts)
local GroveLayout = require(script.Parent.GroveLayout)
local MazeGen = require(script.Parent.MazeGen)

local C = Layout.Colors
local part, trim, standing = CityParts.part, CityParts.trim, CityParts.standing
local M = GroveLayout.Maze

local HedgeMaze = {}

HedgeMaze.REWARD = 15
HedgeMaze.REWARD_EVERY = 600
HedgeMaze.TROPHY_RANGE = 6

local HEDGE = Color3.fromRGB(60, 150, 70)
local HEDGE_DARK = Color3.fromRGB(48, 128, 60)

function HedgeMaze.build(parent: Instance): Model
	local m = CityParts.model(parent, "HedgeMaze")
	local x0, z0, cell = M.x0, M.z0, M.cell
	local x1, z1 = M.rect[2], M.rect[4]
	local base = GroveLayout.WALK_TOP

	part(
		m,
		"MazeFloor",
		Vector3.new(x1 - x0 + 1, base, z1 - z0 + 1),
		CFrame.new((x0 + x1) / 2, base / 2, (z0 + z1) / 2),
		Color3.fromRGB(226, 206, 160)
	)

	local maze = MazeGen.generate({
		cols = M.cols,
		rows = M.rows,
		seed = M.seed,
		clearing = M.clearing,
		openings = { { side = "south", at = M.entranceCol } },
	})
	local h = M.wallHeight
	for i, seg in MazeGen.segments(maze) do
		local color = if i % 2 == 0 then HEDGE else HEDGE_DARK
		if seg.axis == "z" then
			local x = x0 + cell * seg.line
			local za, zb = z0 + cell * (seg.from - 1) - 0.5, z0 + cell * seg.to + 0.5
			standing(m, "Hedge", Vector3.new(1, h, zb - za), x, base, (za + zb) / 2, color)
		else
			local z = z0 + cell * seg.line
			local xa, xb = x0 + cell * (seg.from - 1) - 0.5, x0 + cell * seg.to + 0.5
			standing(m, "Hedge", Vector3.new(xb - xa, h, 1), (xa + xb) / 2, base, z, color)
		end
	end

	-- Trophy on a pedestal in the clearing.
	local t = M.trophy
	local trophy = CityParts.model(m, "Trophy")
	CityParts.pillar(trophy, "Pedestal", 5, 2.4, t.X, base, t.Z, C.White)
	CityParts.disc(trophy, "PedestalRing", 5.6, 0.3, t.X, base + 2.4, t.Z, C.Royal, trim())
	CityParts.pillar(trophy, "TrophyStem", 1, 1.6, t.X, base + 2.4, t.Z, C.Gold, { canCollide = false })
	CityParts.pillar(trophy, "TrophyCup", 2.8, 2.2, t.X, base + 4, t.Z, C.Gold, { canCollide = false })
	for _, dx in { -1.7, 1.7 } do
		part(trophy, "TrophyHandle", Vector3.new(0.6, 1.4, 0.5), CFrame.new(t.X + dx, base + 5.2, t.Z), C.Gold, trim())
	end
	local star = part(
		trophy,
		"TrophyGlow",
		Vector3.new(1.4, 1.4, 1.4),
		CFrame.new(t.X, base + 6.9, t.Z) * CFrame.Angles(0, 0, math.rad(45)),
		C.Gold,
		trim(Enum.Material.Neon)
	)
	local light = Instance.new("PointLight")
	light.Color = C.Gold
	light.Range = 18
	light.Brightness = 2
	light.Parent = star

	-- Gate sign over the entrance.
	local gx = x0 + cell * (M.entranceCol - 0.5)
	local gz = z1 + 1.5
	for _, dx in { -5.2, 5.2 } do
		standing(m, "GatePost", Vector3.new(1.2, 12.6, 1.2), gx + dx, base, gz, C.Wood)
	end
	local sign = part(m, "GateSign", Vector3.new(11.6, 2.6, 0.6), CFrame.new(gx, base + 11.3, gz), C.Dark)
	CityParts.sign(sign, Enum.NormalId.Back, "HEDGE MAZE", C.Gold)
	CityParts.sign(sign, Enum.NormalId.Front, "WELL DONE, HERO!", C.Gold)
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

type Run = { startedAt: number?, done: boolean, best: number?, lastReward: number? }
local runs: { [Player]: Run } = {}
local ctxRef: Context? = nil

function HedgeMaze.start(ctx: Context)
	ctxRef = ctx
	Players.PlayerRemoving:Connect(function(player)
		runs[player] = nil
	end)
end

-- Called by MiniGames about 7 times a second for each player near the Grove.
function HedgeMaze.update(player: Player, pos: Vector3)
	local ctx = ctxRef
	if not ctx then
		return
	end
	local run = runs[player]
	local inside = GroveLayout.inRect(M.rect, pos.X, pos.Z) and pos.Y < M.wallHeight + 6
	if not run then
		if not inside then
			return
		end
		run = { startedAt = nil, done = false, best = nil, lastReward = nil }
		runs[player] = run
	end
	local r = run :: Run
	if not GroveLayout.inRect(M.rect, pos.X, pos.Z, 2) then
		if r.startedAt and not r.done then
			ctx.fire(player, "mazeCancel")
		end
		r.startedAt = nil
		r.done = false
		return
	end
	if not inside then
		return
	end
	local now = ctx.now()
	if not r.startedAt and not r.done then
		r.startedAt = now
		ctx.fire(player, "mazeStart")
		return
	end
	if r.done or not r.startedAt then
		return
	end
	local t = M.trophy
	local flat = Vector3.new(pos.X - t.X, 0, pos.Z - t.Z).Magnitude
	if flat > HedgeMaze.TROPHY_RANGE then
		return
	end
	-- Reached the trophy.
	r.done = true
	local time = now - (r.startedAt :: number)
	local isBest = r.best == nil or time < (r.best :: number)
	if isBest then
		r.best = time
	end
	local glow = 0
	if r.lastReward == nil or now - (r.lastReward :: number) >= HedgeMaze.REWARD_EVERY then
		r.lastReward = now
		glow = ctx.grant(player, HedgeMaze.REWARD, "Maze trophy")
	end
	local waitLeft = if glow > 0 then 0 else math.max(0, HedgeMaze.REWARD_EVERY - (now - (r.lastReward :: number)))
	ctx.fire(player, "mazeDone", { time = time, best = r.best, newBest = isBest, glow = glow, wait = waitLeft })
end

return HedgeMaze
