--[[
	MiniGames - Game Grove
	----------------------
	A district of mini-games west of the play park (Zones "GameGrove",
	X -370..-200, Z -175..55). Everything lives under workspace.BrightvilleGames.

	  * Color Rush   (ColorRush.luau)  server-wide round on a 7x7 color floor
	  * Hedge Maze   (HedgeMaze.luau)  find the glowing trophy, "Maze time"
	  * Lily-pad Hop (LilyHop.luau)    hop across the pond, timed
	  * Scenery here: the walk in from the play park, the arrival plaza, the
	    GAME GROVE arch, benches, lamps and trees.

	MiniGames.build() makes the parts (skips if BrightvilleGames exists).
	MiniGames.init() starts the games. It makes one RemoteEvent,
	ReplicatedStorage.Remotes.MiniGames, used server -> client only:
	  * attributes on it carry the Color Rush state (RushPhase, RushEndsAt,
	    RushColor, RushColorValue, RushBeat, RushBeats, RushAlive, RushPlayers),
	  * FireClient(kind, payload) sends personal events (joined, out, times).
	The client never sends anything that matters; any message from it is
	rate limited and ignored. Glow is only granted here, through
	GlowService.grant (hourly cap), inside pcall.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.Parent.city.CityParts)
local RateLimiter = require(script.Parent.Parent.RateLimiter)
local GroveLayout = require(script.Parent.GroveLayout)
local ColorRush = require(script.Parent.ColorRush)
local HedgeMaze = require(script.Parent.HedgeMaze)
local LilyHop = require(script.Parent.LilyHop)

local C = Layout.Colors
local part, trim, standing = CityParts.part, CityParts.trim, CityParts.standing

local MiniGames = {}

MiniGames.ROOT_NAME = "BrightvilleGames"
MiniGames.REMOTE_NAME = "MiniGames"
MiniGames.partCount = 0

local started = false

---------------------------------------------------------------------------
-- Scenery
---------------------------------------------------------------------------

local function walk(parent: Instance, name: string, rect: { number }, color: Color3)
	local top = GroveLayout.WALK_TOP
	part(
		parent,
		name,
		Vector3.new(rect[2] - rect[1], top, rect[4] - rect[3]),
		CFrame.new((rect[1] + rect[2]) / 2, top / 2, (rect[3] + rect[4]) / 2),
		color
	)
end

local function bench(parent: Instance, x: number, z: number, facing: Vector3)
	-- `facing` is the flat direction a sitter looks.
	local m = CityParts.model(parent, "Bench")
	local base = GroveLayout.WALK_TOP
	local cf = CFrame.lookAt(Vector3.new(x, 0, z), Vector3.new(x, 0, z) + facing)
	local function at(dx: number, y: number, dz: number): CFrame
		return cf * CFrame.new(dx, y, dz)
	end
	for _, dx in { -1.9, 1.9 } do
		part(m, "BenchLeg", Vector3.new(0.5, 1.4, 1.6), at(dx, base + 0.7, 0), C.Dark)
	end
	local seat = part(m, "BenchSeat", Vector3.new(5, 0.5, 2), at(0, base + 1.65, 0), C.Wood, { className = "Seat" })
	seat.CanTouch = true
	part(m, "BenchBack", Vector3.new(5, 1.8, 0.4), at(0, base + 2.8, 0.85), C.Wood)
end

local function lamp(parent: Instance, x: number, z: number)
	local m = CityParts.model(parent, "GroveLamp")
	local base = GroveLayout.WALK_TOP
	standing(m, "LampBase", Vector3.new(1.4, 0.6, 1.4), x, base, z, C.Dark)
	CityParts.pillar(m, "LampPole", 0.5, 9, x, base + 0.6, z, C.Dark)
	local bulb = part(
		m,
		"LampLight",
		Vector3.new(1.6, 1.6, 1.6),
		CFrame.new(x, base + 10.4, z),
		Color3.fromRGB(255, 236, 170),
		{ shape = Enum.PartType.Ball, material = Enum.Material.Neon, canCollide = false, castShadow = false }
	)
	local light = Instance.new("PointLight")
	light.Range = 16
	light.Brightness = 1.2
	light.Color = Color3.fromRGB(255, 226, 170)
	light.Parent = bulb
end

local function tree(parent: Instance, x: number, z: number, size: number)
	local m = CityParts.model(parent, "GroveTree")
	local trunkH = 4 + size * 0.5
	CityParts.pillar(m, "Trunk", 1.4, trunkH, x, 0, z, C.Trunk)
	part(
		m,
		"Leaves",
		Vector3.new(size, size, size),
		CFrame.new(x, trunkH + size / 2 - 0.8, z),
		C.Leaf,
		{ shape = Enum.PartType.Ball, canCollide = false }
	)
end

local function buildScenery(root: Instance)
	local m = CityParts.model(root, "Grove")
	local W = GroveLayout.Walks
	walk(m, "EastPath", W.EastPath, C.Paving)
	walk(m, "GrovePlaza", W.Plaza, C.Paving)
	walk(m, "NorthWalk", W.NorthWalk, C.Paving)
	walk(m, "CrossWalk", W.CrossWalk, C.Paving)
	walk(m, "MazeWalk", W.MazeWalk, C.Paving)
	-- A green stripe down the middle of the path in, like a welcome mat.
	local ep = W.EastPath
	part(
		m,
		"PathStripe",
		Vector3.new(ep[2] - ep[1], 0.04, 1.2),
		CFrame.new((ep[1] + ep[2]) / 2, GroveLayout.WALK_TOP + 0.02, (ep[3] + ep[4]) / 2),
		Color3.fromRGB(120, 210, 90),
		trim()
	)

	-- GAME GROVE arch over the path where it meets the plaza.
	local a = GroveLayout.Arch
	local archM = CityParts.model(m, "GroveArch")
	for _, side in { -1, 1 } do
		standing(archM, "ArchPillar", Vector3.new(2, a.height, 2), a.x, 0, side * a.halfSpan, C.Royal)
		standing(
			archM,
			"ArchPillarCap",
			Vector3.new(2.6, 0.6, 2.6),
			a.x,
			a.height,
			side * a.halfSpan,
			C.Gold,
			{ castShadow = false }
		)
	end
	local beam =
		part(archM, "ArchSign", Vector3.new(2, 4, a.halfSpan * 2 + 4), CFrame.new(a.x, a.height + 2.6, 0), C.Royal)
	CityParts.sign(beam, Enum.NormalId.Right, "GAME GROVE", C.Gold)
	CityParts.sign(beam, Enum.NormalId.Left, "GAME GROVE", C.Gold)
	part(
		archM,
		"ArchGlow",
		Vector3.new(2.2, 0.3, a.halfSpan * 2 + 4.2),
		CFrame.new(a.x, a.height + 4.75, 0),
		Color3.fromRGB(120, 210, 90),
		trim(Enum.Material.Neon)
	)

	-- Benches: around the plaza, by the pond and by the maze gate.
	bench(m, -232, -36, Vector3.new(-1, 0, 0))
	bench(m, -232, 2, Vector3.new(-1, 0, 0))
	bench(m, -262, -76, Vector3.new(0, 0, -1))
	bench(m, -250, -76, Vector3.new(0, 0, -1))
	bench(m, -347, -84, Vector3.new(1, 0, 0))

	-- Lamps.
	for _, p in { { -203, -38 }, { -203, -12 }, { -229, -42 }, { -280, -60 }, { -330, -60 }, { -214, -100 } } do
		lamp(m, p[1], p[2])
	end

	-- Trees on open lawn.
	for _, t in
		{
			{ -318, -38, 9 },
			{ -332, -8, 10 },
			{ -326, 18, 8 },
			{ -355, -80, 9 },
			{ -205, -66, 8 },
			{ -258, -150, 10 },
			{ -222, -142, 9 },
			{ -292, -160, 8 },
			{ -207, 22, 9 },
		}
	do
		tree(m, t[1], t[2], t[3])
	end
end

function MiniGames.build()
	if workspace:FindFirstChild(MiniGames.ROOT_NAME) then
		return
	end
	local before = CityParts.count
	local root = Instance.new("Model")
	root.Name = MiniGames.ROOT_NAME
	buildScenery(root)
	ColorRush.build(root)
	HedgeMaze.build(root)
	LilyHop.build(root)
	root.Parent = workspace
	MiniGames.partCount = CityParts.count - before
	print(string.format("[MiniGames] Game Grove built (%d parts).", MiniGames.partCount))
end

---------------------------------------------------------------------------
-- Runtime
---------------------------------------------------------------------------

local function rootOf(player: Player): BasePart?
	local character = player.Character
	local hrp = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if hrp and hrp:IsA("BasePart") and humanoid and humanoid.Health > 0 then
		return hrp
	end
	return nil
end

function MiniGames.init()
	if started then
		return
	end
	started = true
	if not workspace:FindFirstChild(MiniGames.ROOT_NAME) then
		MiniGames.build()
	end

	local remotes = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotes then
		local folder = Instance.new("Folder")
		folder.Name = "Remotes"
		folder.Parent = ReplicatedStorage
		remotes = folder
	end
	local remote = (remotes :: Instance):FindFirstChild(MiniGames.REMOTE_NAME) :: RemoteEvent?
	if not remote then
		local r = Instance.new("RemoteEvent")
		r.Name = MiniGames.REMOTE_NAME
		r.Parent = remotes
		remote = r
	end
	local event = remote :: RemoteEvent

	-- The client has nothing to tell us; drop anything it sends (rate limited
	-- so a flood can't cost more than a table lookup).
	local inbound = RateLimiter.new(30, 60, 0.2)
	event.OnServerEvent:Connect(function(player: Player)
		inbound:check(player.UserId)
	end)

	-- GlowService may be missing or not started (headless QA): grant quietly gives 0.
	local grantFn: ((Player, number, string) -> number)? = nil
	local okGlow, glowService = pcall(function()
		return require(script.Parent.Parent.games.GlowService) :: any
	end)
	if okGlow and type(glowService) == "table" and type(glowService.grant) == "function" then
		grantFn = glowService.grant
	end
	local function grant(player: Player, amount: number, reason: string): number
		if not grantFn or player.Parent ~= Players then
			return 0
		end
		local ok, given = pcall(grantFn :: any, player, amount, reason)
		return if ok and type(given) == "number" then given else 0
	end

	local function fire(player: Player, kind: string, payload: any?)
		if player.Parent == Players then
			pcall(event.FireClient, event, player, kind, payload)
		end
	end
	local function fireAll(kind: string, payload: any?)
		pcall(event.FireAllClients, event, kind, payload)
	end
	local function setAttr(name: string, value: any)
		event:SetAttribute(name, value)
	end
	local function now(): number
		return workspace:GetServerTimeNow()
	end

	-- A short win sting on the scoreboard (only an id already verified in Life.AUDIO).
	local winSound: Sound? = nil
	pcall(function()
		local life = require(script.Parent.Parent.world.Life) :: any
		local root = workspace:FindFirstChild(MiniGames.ROOT_NAME)
		local rush = root and root:FindFirstChild("ColorRush")
		local board = rush and rush:FindFirstChild("Scoreboard")
		if board and life.AUDIO then
			winSound = CityParts.sound(board, "WinSound", life.AUDIO.fanfare, 0.6, 140)
		end
	end)

	ColorRush.start({
		fire = fire,
		fireAll = fireAll,
		grant = grant,
		setAttr = setAttr,
		now = now,
		rootOf = rootOf,
		sound = winSound,
	})
	HedgeMaze.start({ fire = fire, grant = grant, now = now })
	LilyHop.start({ fire = fire, grant = grant, now = now })

	-- Maze and pond runs are judged from server positions, ~7 times a second,
	-- only for players inside (or right next to) the Grove.
	local zone = GroveLayout.ZONE
	task.spawn(function()
		while true do
			task.wait(0.15)
			for _, player in Players:GetPlayers() do
				local root = rootOf(player)
				if root then
					local pos = root.Position
					if GroveLayout.inRect(zone, pos.X, pos.Z, 10) then
						local ok, err = pcall(function()
							HedgeMaze.update(player, pos)
							LilyHop.update(player, pos)
						end)
						if not ok then
							warn("[MiniGames] update error: " .. tostring(err))
						end
					end
				end
			end
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		inbound:clear(player.UserId)
	end)
end

return MiniGames
