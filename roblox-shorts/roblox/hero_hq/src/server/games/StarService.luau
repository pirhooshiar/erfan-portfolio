--[[
	StarService
	-----------
	Cheer Stars: 20 small gold stars around Brightville (QuestSpots.stars).
	Each one gives +1 Glow. Stars are per-player: every player sees and grabs
	their own set (drawn by the client), so nobody fights over them.

	The client only says "I touched star 7". The server checks, in order:
	  * 7 is a real star id,
	  * star 7 has respawned for THIS player (45 seconds after the last grab),
	  * the player's HumanoidRootPart is within 10 studs of star 7,
	  * the player has grabbed fewer than 40 stars in the last minute.
	Extra or bad pickups are ignored (and logged, at most every 30 seconds).
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Glow = require(ReplicatedStorage.Shared.Glow)
local QuestSpots = require(ReplicatedStorage.Shared.QuestSpots)
local RateLimiter = require(script.Parent.Parent.RateLimiter)
local GlowService = require(script.Parent.GlowService)

local StarService = {}

local PICKUP_RANGE = 10
local STARS_PER_MINUTE = 40
local LOG_EVERY = 30

-- nextReady[player][starId] = os.clock() when that star is back for them.
local nextReady: { [Player]: { [number]: number } } = {}
local lastLog: { [Player]: number } = {}
local starLimiter = RateLimiter.new(STARS_PER_MINUTE, 60, 0)

local function logOnce(player: Player, message: string)
	local now = os.clock()
	if not lastLog[player] or now - lastLog[player] > LOG_EVERY then
		lastLog[player] = now
		warn(string.format("[StarService] %s (%d): %s", player.Name, player.UserId, message))
	end
end

local function onStar(player: Player, id: any)
	if type(id) ~= "number" or id ~= math.floor(id) then
		return
	end
	local position = QuestSpots.stars[id]
	if not position then
		return
	end
	local ready = nextReady[player]
	if not ready then
		ready = {}
		nextReady[player] = ready
	end

	local now = os.clock()
	local readyAt = ready[id] or 0
	if now < readyAt then
		-- Not back yet: tell the client how long, so it stays hidden.
		GlowService.fire(player, "starSync", { id = id, wait = readyAt - now })
		return
	end

	local distance = GlowService.distanceTo(player, position)
	if not distance or distance > PICKUP_RANGE then
		logOnce(player, string.format("star %d too far (%.1f studs)", id, distance or -1))
		GlowService.fire(player, "starSync", { id = id, wait = 0 })
		return
	end

	if not starLimiter:check(player.UserId) then
		logOnce(player, "more than " .. STARS_PER_MINUTE .. " stars a minute; ignoring extras")
		GlowService.fire(player, "starSync", { id = id, wait = 0 })
		return
	end

	ready[id] = now + Glow.STAR_RESPAWN_SECONDS
	GlowService.fire(player, "star", { id = id, wait = Glow.STAR_RESPAWN_SECONDS })
	GlowService.grant(player, Glow.REWARD.star, "Cheer Star")
end

function StarService.init()
	GlowService.onRequest("star", onStar)

	-- The client gets the stars that are still respawning with its state.
	GlowService.addStateProvider(function(player, state)
		local waits = {}
		local ready = nextReady[player]
		if ready then
			local now = os.clock()
			for id, readyAt in ready do
				if readyAt > now then
					waits[tostring(id)] = readyAt - now
				end
			end
		end
		state.starWaits = waits
	end)

	Players.PlayerRemoving:Connect(function(player)
		nextReady[player] = nil
		lastLog[player] = nil
		starLimiter:clear(player.UserId)
	end)
end

return StarService
