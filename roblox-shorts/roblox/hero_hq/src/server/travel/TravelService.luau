--[[
	TravelService
	-------------
	The server side of the "Places" menu (src/client/Places.client.luau).

	Remote (created here): ReplicatedStorage.Remotes.Travel (RemoteEvent)
	  client -> server  Travel:FireServer(zoneId: string)
	  server -> client  Travel:FireClient(player, result: string, extra: any)
	      "arrived", zoneId     - you were moved
	      "wait", seconds        - too soon after the last trip (one per 4 s)
	      "no", reason           - could not travel right now

	Rules: the zone id must be a string in Zones.byId; one trip per player per
	4 seconds; a seated player is unseated first; the character lands on the
	zone's `spot` plus a small random offset (within 3 studs) so friends don't
	stack, looking at the zone's `face`. Travel gives no rewards.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local RateLimiter = require(script.Parent.Parent.RateLimiter)

local TravelService = {}

local REMOTE_NAME = "Travel"
local COOLDOWN = 4
local SPREAD = 3

local started = false

local function zonesModule(): any
	local shared = ReplicatedStorage:WaitForChild("Shared", 10)
	local module = shared and shared:FindFirstChild("Zones")
	if not module then
		return nil
	end
	return require(module :: ModuleScript)
end

local function getRemote(): RemoteEvent
	local remotes = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotes then
		remotes = Instance.new("Folder")
		remotes.Name = "Remotes"
		remotes.Parent = ReplicatedStorage
	end
	local existing = (remotes :: Instance):FindFirstChild(REMOTE_NAME)
	if existing and existing:IsA("RemoteEvent") then
		return existing
	end
	local remote = Instance.new("RemoteEvent")
	remote.Name = REMOTE_NAME
	remote.Parent = remotes
	return remote
end

-- A random point within `SPREAD` studs of the spot, on the same height.
local function scatter(spot: Vector3): Vector3
	local angle = math.random() * math.pi * 2
	local radius = math.sqrt(math.random()) * SPREAD
	return spot + Vector3.new(math.cos(angle) * radius, 0, math.sin(angle) * radius)
end

local function unseat(humanoid: Humanoid)
	local seat = humanoid.SeatPart
	if not seat then
		return
	end
	local weld = seat:FindFirstChild("SeatWeld")
	if weld then
		weld:Destroy()
	end
	humanoid.Sit = false
end

function TravelService.init()
	if started then
		return
	end
	local Zones = zonesModule()
	if not Zones then
		warn("[HeroHQ] TravelService: Shared.Zones not found, travel is off")
		return
	end
	started = true

	local remote = getRemote()
	local limiter = RateLimiter.new(1, COOLDOWN, COOLDOWN)

	remote.OnServerEvent:Connect(function(player: Player, zoneId: any)
		if typeof(zoneId) ~= "string" or #zoneId > 40 then
			return
		end
		local zone = Zones.byId[zoneId]
		if not zone then
			return
		end

		local character = player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if not (character and humanoid and root) or humanoid.Health <= 0 then
			remote:FireClient(player, "no", "notready")
			return
		end

		local ok, waitSeconds = limiter:check(player.UserId)
		if not ok then
			remote:FireClient(player, "wait", math.max(1, math.ceil(waitSeconds)))
			return
		end

		if humanoid.SeatPart then
			unseat(humanoid)
		end

		local spot: Vector3 = zone.spot
		local face: Vector3 = zone.face
		local from = scatter(spot) + Vector3.new(0, 3, 0)
		local look = Vector3.new(face.X, from.Y, face.Z)
		if (look - from).Magnitude < 0.1 then
			look = from + Vector3.new(0, 0, -1)
		end
		local rootPart = root :: BasePart
		local model = character :: Model
		local moved = pcall(function()
			-- Stop any running/falling momentum so you don't slide on arrival.
			rootPart.AssemblyLinearVelocity = Vector3.zero
			model:PivotTo(CFrame.lookAt(from, look))
		end)
		if moved then
			remote:FireClient(player, "arrived", zone.id)
		else
			remote:FireClient(player, "no", "blocked")
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		limiter:clear(player.UserId)
	end)
end

return TravelService
