--[[
	NightShow
	---------
	Runtime for Starlight Hill (server side):
	  * Night lantern show: while it is night (Lighting.ClockTime >= 18.5 or
	    < 5.5, read only - DayNight drives the clock), a wave of glowing paper
	    lanterns floats up from the hill about every 80 seconds. The server
	    only says "wave" (RemoteEvent LandmarkFX); each client spawns, tweens
	    and cleans up its own local lantern parts. While the show is on,
	    workspace attribute NightEvent = "Lanterns" (cleared at dawn).
	    The path lamps, stand lantern and the star beacon light up at night.
	  * "Release a lantern" prompt at the lantern stand: rate-limited per
	    player and for the whole server; every client sees the lantern.
	  * "Look at the stars" telescope prompt: tells that one client to show
	    the sky view. The first look each day gives +5 Glow (optional).
	The client never sends anything on LandmarkFX; any client message is
	rate-limited and ignored.
]]

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RateLimiter = require(script.Parent.Parent.RateLimiter)
local Spec = require(script.Parent.LandmarkSpec)

local NightShow = {}

local GAZE_GLOW = 5

local started = false

local function getRemote(): RemoteEvent?
	local folder = ReplicatedStorage:FindFirstChild("Remotes")
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = "Remotes"
		folder.Parent = ReplicatedStorage
	end
	local existing = folder:FindFirstChild(Spec.REMOTE_NAME)
	if existing and existing:IsA("RemoteEvent") then
		return existing
	end
	local remote = Instance.new("RemoteEvent")
	remote.Name = Spec.REMOTE_NAME
	remote.Parent = folder
	return remote
end

local function grantGlow(player: Player, amount: number, reason: string)
	local ok, err = pcall(function()
		local GlowService = require(script.Parent.Parent.games.GlowService) :: any
		GlowService.grant(player, math.min(amount, 10), reason)
	end)
	if not ok then
		warn("[Landmarks] glow grant skipped: " .. tostring(err))
	end
end

local function dayKey(): string
	return os.date("!%Y-%m-%d") :: string
end

export type Parts = {
	model: Model,
	telescopePrompt: ProximityPrompt?,
	lanternPrompt: ProximityPrompt?,
	nightLights: { PointLight },
}

function NightShow.start(parts: Parts)
	if started then
		return
	end
	started = true

	local remote = getRemote()
	local model = parts.model

	-- Clients never send on this remote; anything they do send is counted and dropped.
	local junkLimiter = RateLimiter.new(5, 10, 0)
	if remote then
		remote.OnServerEvent:Connect(function(player: Player)
			junkLimiter:check(player.UserId)
		end)
	end

	local function fireAll(...: any)
		if remote then
			remote:FireAllClients(...)
		end
	end

	-- Night lights.
	local lightsOn: boolean? = nil
	local function setLights(on: boolean)
		if lightsOn == on then
			return
		end
		lightsOn = on
		for _, light in parts.nightLights do
			if light.Parent then
				light.Enabled = on
			end
		end
	end

	-- Lantern waves.
	local waveCount = 0
	local function wave()
		waveCount += 1
		local seed = math.floor(workspace:GetServerTimeNow() * 10) % 100000
		model:SetAttribute("LanternWave", waveCount)
		fireAll("wave", seed)
	end

	task.spawn(function()
		local wasNight: boolean? = nil
		local nextWaveAt = math.huge
		while true do
			local clock = Lighting.ClockTime
			local night = Spec.isNight(clock)
			if night ~= wasNight then
				wasNight = night
				setLights(night)
				if night then
					workspace:SetAttribute("NightEvent", "Lanterns")
					nextWaveAt = os.clock() + Spec.FIRST_WAVE_DELAY
				else
					if workspace:GetAttribute("NightEvent") == "Lanterns" then
						workspace:SetAttribute("NightEvent", nil)
					end
					nextWaveAt = math.huge
				end
			end
			if night and os.clock() >= nextWaveAt then
				nextWaveAt = os.clock() + Spec.WAVE_EVERY
				if workspace:GetAttribute("FilmScene") ~= true then
					wave()
				end
			end
			task.wait(1)
		end
	end)

	-- Release a lantern (any time of day; prettiest at night).
	local playerLimiter = RateLimiter.new(4, 60, 8)
	local serverLimiter = RateLimiter.new(12, 10, 0)
	local lanternPrompt = parts.lanternPrompt
	if lanternPrompt then
		lanternPrompt.Triggered:Connect(function(player: Player)
			if not playerLimiter:check(player.UserId) then
				return
			end
			if not serverLimiter:check("all") then
				return
			end
			local s = Spec.LANTERN_STAND
			local from = Vector3.new(s.X, 4.6, s.Z + 1.4)
			fireAll("release", from, math.random(1, 4))
		end)
	end

	-- Telescope.
	local gazeLimiter = RateLimiter.new(4, 60, 7)
	local lookedToday: { [number]: string } = {}
	local telescopePrompt = parts.telescopePrompt
	if telescopePrompt then
		telescopePrompt.Triggered:Connect(function(player: Player)
			if not gazeLimiter:check(player.UserId) then
				return
			end
			if remote then
				remote:FireClient(player, "gaze")
			end
			local today = dayKey()
			if lookedToday[player.UserId] ~= today then
				lookedToday[player.UserId] = today
				grantGlow(player, GAZE_GLOW, "Looked at the stars")
			end
		end)
	end

	Players.PlayerRemoving:Connect(function(player: Player)
		playerLimiter:clear(player.UserId)
		gazeLimiter:clear(player.UserId)
		junkLimiter:clear(player.UserId)
	end)
end

return NightShow
