--[[
	ColorRush
	---------
	The headline Game Grove round, server-wide, every ROUND_EVERY seconds.

	  * 10 seconds before a round everyone hears "Color Rush in 10s!".
	  * Whoever stands on the 7 x 7 tile floor when it starts is in.
	  * Each beat the floor calls a colour (the scoreboard and the client
	    banner show it, and those tiles glow). After a short countdown every
	    other tile goes see-through and non-solid for DROP_TIME seconds.
	    Anyone on a wrong tile drops 7 studs onto the soft bouncy pad below
	    and is out for this round. They just walk out and up the ramp again.
	    No damage, no respawn.
	  * Countdowns shrink every beat. With 2+ players the last one standing
	    wins; otherwise everyone still up after BEATS beats wins.
	  * Glow (server only, through the `grant` passed in, which is
	    GlowService.grant and its hourly cap): +10 for playing, +25 for winning,
	    at most once per player per MIN_REWARD_GAP seconds.

	Who is in and who fell is decided only from server-side positions.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.Parent.city.CityParts)
local GroveLayout = require(script.Parent.GroveLayout)

local C = Layout.Colors
local part, trim, standing = CityParts.part, CityParts.trim, CityParts.standing
local R = GroveLayout.Rush
local RECT = R.rect

local ColorRush = {}

ColorRush.ROUND_EVERY = 150 -- seconds from one round start to the next
ColorRush.FIRST_ROUND = 60 -- seconds after the server starts
ColorRush.WARN_BEFORE = 10
ColorRush.BEATS = 10
ColorRush.DROP_TIME = 2
ColorRush.REST_TIME = 1.4
ColorRush.PLAY_REWARD = 10
ColorRush.WIN_REWARD = 25
ColorRush.MIN_REWARD_GAP = 60

ColorRush.COLORS = {
	{ name = "RED", color = C.Red },
	{ name = "BLUE", color = C.Royal },
	{ name = "YELLOW", color = C.Gold },
	{ name = "GREEN", color = C.Grass },
}

-- Countdown before the drop on beat `beat` (1-based): 4.2 s down to 1.6 s.
function ColorRush.callTime(beat: number): number
	return math.max(1.6, 4.2 - (beat - 1) * 0.3)
end

export type Context = {
	fire: (Player, string, any?) -> (),
	fireAll: (string, any?) -> (),
	grant: (Player, number, string) -> number,
	setAttr: (string, any) -> (),
	now: () -> number,
	rootOf: (Player) -> BasePart?,
	sound: Sound?,
}

local tiles: { BasePart } = {}
local tileColor: { number } = {}
local boardLabels: { main: { TextLabel }, sub: { TextLabel } } = { main = {}, sub = {} }

---------------------------------------------------------------------------
-- Build
---------------------------------------------------------------------------

local function boardFace(board: BasePart, face: Enum.NormalId)
	local gui = Instance.new("SurfaceGui")
	gui.Name = "RushBoard" .. face.Name
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 30
	gui.LightInfluence = 0
	gui.Parent = board
	local function label(name: string, y: number, h: number, color: Color3, text: string): TextLabel
		local l = Instance.new("TextLabel")
		l.Name = name
		l.BackgroundTransparency = 1
		l.Position = UDim2.fromScale(0.04, y)
		l.Size = UDim2.fromScale(0.92, h)
		l.Font = Enum.Font.FredokaOne
		l.TextScaled = true
		l.TextColor3 = color
		l.Text = text
		l.Parent = gui
		return l
	end
	label("Title", 0.04, 0.22, C.Gold, "COLOR RUSH")
	table.insert(boardLabels.main, label("Main", 0.3, 0.38, C.White, "Get ready!"))
	table.insert(boardLabels.sub, label("Sub", 0.72, 0.2, C.Paving, "Stand on the color floor to join"))
end

function ColorRush.build(parent: Instance): Model
	local m = CityParts.model(parent, "ColorRush")
	local top = R.top
	local th = R.thickness
	local size = R.tile * R.count
	local x1, z1 = RECT[2], RECT[4]

	-- Soft, bouncy landing pad under the whole floor.
	local pad = part(
		m,
		"SoftPad",
		Vector3.new(size, 0.4, size),
		CFrame.new(R.x0 + size / 2, 0.2, R.z0 + size / 2),
		Color3.fromRGB(150, 205, 250)
	)
	pad.CustomPhysicalProperties = PhysicalProperties.new(0.7, 0.5, 0.75, 1, 100)

	-- Tiles.
	table.clear(tiles)
	table.clear(tileColor)
	for i = 0, R.count - 1 do
		for j = 0, R.count - 1 do
			local idx = (i + j * 3) % #ColorRush.COLORS + 1
			local t = part(
				m,
				"Tile",
				Vector3.new(R.tile, th, R.tile),
				CFrame.new(R.x0 + R.tile * (i + 0.5), top - th / 2, R.z0 + R.tile * (j + 0.5)),
				ColorRush.COLORS[idx].color
			)
			table.insert(tiles, t)
			table.insert(tileColor, idx)
		end
	end

	-- Low rail around the floor (west, north, south, and the east corners
	-- past the deck), 1.2 studs above the tiles, on slim posts just outside.
	local railBottom, railTop = top - th, top + 1.2
	local railY, railH = (railBottom + railTop) / 2, railTop - railBottom
	local function rail(xa: number, xb: number, za: number, zb: number)
		part(m, "Rail", Vector3.new(xb - xa, railH, zb - za), CFrame.new((xa + xb) / 2, railY, (za + zb) / 2), C.White)
	end
	local d = R.deck
	rail(R.x0 - 0.8, R.x0, R.z0 - 0.8, z1 + 0.8) -- west
	rail(R.x0, x1 + 0.8, R.z0 - 0.8, R.z0) -- north
	rail(R.x0, x1 + 0.8, z1, z1 + 0.8) -- south
	rail(x1, x1 + 0.8, R.z0, d[3]) -- east, north of the deck
	rail(x1, x1 + 0.8, d[4], z1) -- east, south of the deck
	part(
		m,
		"RailGlow",
		Vector3.new(0.5, 0.15, size + 1.6),
		CFrame.new(R.x0 - 0.4, railTop + 0.075, R.z0 + size / 2),
		C.Gold,
		trim(Enum.Material.Neon)
	)
	local wx, nz, sz, ex = R.x0 - 0.4, R.z0 - 0.4, z1 + 0.4, x1 + 0.4
	for _, p in
		{
			Vector2.new(wx, nz),
			Vector2.new(wx, sz),
			Vector2.new(wx, R.z0 + size / 2),
			Vector2.new(R.x0 + size / 2, nz),
			Vector2.new(R.x0 + size / 2, sz),
			Vector2.new(ex, nz),
			Vector2.new(ex, sz),
		}
	do
		standing(m, "FloorPost", Vector3.new(0.8, railBottom, 0.8), p.X, 0, p.Y, C.Concrete)
	end

	-- Lobby deck (same height as the floor) and the ramp up from the plaza.
	local deckW, deckL = d[2] - d[1], d[4] - d[3]
	standing(m, "Deck", Vector3.new(deckW, top, deckL), (d[1] + d[2]) / 2, 0, (d[3] + d[4]) / 2, C.Wood)
	part(
		m,
		"DeckTrim",
		Vector3.new(0.3, 0.3, deckL),
		CFrame.new(d[2] - 0.15, top - 0.6, (d[3] + d[4]) / 2),
		C.Royal,
		trim()
	)
	local rp = R.ramp
	local rampLen, rampW = rp[2] - rp[1], rp[4] - rp[3]
	part(
		m,
		"Ramp",
		Vector3.new(rampW, top, rampLen),
		CFrame.new((rp[1] + rp[2]) / 2, top / 2, (rp[3] + rp[4]) / 2) * CFrame.Angles(0, math.rad(-90), 0),
		C.Wood,
		{ className = "WedgePart" }
	)
	-- Deck rails at the two ends and either side of the ramp.
	local railTop = top + 2.4
	for _, seg in { { d[3], d[3] + 0.6, d[1], d[2] }, { d[4] - 0.6, d[4], d[1], d[2] } } do
		part(
			m,
			"DeckRail",
			Vector3.new(seg[4] - seg[3], 2.4, seg[2] - seg[1]),
			CFrame.new((seg[3] + seg[4]) / 2, top + 1.2, (seg[1] + seg[2]) / 2),
			C.White
		)
	end
	for _, seg in { { d[3] + 0.6, rp[3] }, { rp[4], d[4] - 0.6 } } do
		part(
			m,
			"DeckRail",
			Vector3.new(0.6, 2.4, seg[2] - seg[1]),
			CFrame.new(d[2] - 0.3, top + 1.2, (seg[1] + seg[2]) / 2),
			C.White
		)
	end
	part(
		m,
		"DeckRailGlow",
		Vector3.new(deckW, 0.2, 0.7),
		CFrame.new((d[1] + d[2]) / 2, railTop + 0.1, d[3] + 0.3),
		C.Gold,
		trim(Enum.Material.Neon)
	)

	-- Scoreboard on two posts, north of the floor; text on both faces.
	local b = R.board
	local bx0, bx1 = b.x - b.width / 2, b.x + b.width / 2
	for _, px in { bx0 - 0.8, bx1 + 0.8 } do
		standing(m, "BoardPost", Vector3.new(1.6, b.y1 + 1, 1.6), px, 0, b.z, C.Dark)
	end
	local board =
		part(m, "Scoreboard", Vector3.new(b.width, b.y1 - b.y0, 1), CFrame.new(b.x, (b.y0 + b.y1) / 2, b.z), C.Dark)
	part(
		m,
		"BoardGlow",
		Vector3.new(b.width + 3.2, 0.4, 1.4),
		CFrame.new(b.x, b.y1 + 1.2, b.z),
		C.Gold,
		{ material = Enum.Material.Neon, castShadow = false }
	)
	table.clear(boardLabels.main)
	table.clear(boardLabels.sub)
	boardFace(board, Enum.NormalId.Back)
	boardFace(board, Enum.NormalId.Front)

	-- Bleachers to the south, facing the floor (north).
	local bl = R.bleachers
	for row = 1, bl.rows do
		local h = bl.rise * row
		local z = bl.z0 + bl.depth * (row - 0.5)
		standing(
			m,
			"Bleacher",
			Vector3.new(bl.x1 - bl.x0, h, bl.depth),
			(bl.x0 + bl.x1) / 2,
			0,
			z,
			if row % 2 == 1 then C.Royal else C.White
		)
	end
	local backZ = bl.z0 + bl.depth * bl.rows + 0.3
	standing(
		m,
		"BleacherBack",
		Vector3.new(bl.x1 - bl.x0, bl.rise * bl.rows + 2.2, 0.6),
		(bl.x0 + bl.x1) / 2,
		0,
		backZ,
		C.Royal
	)
	part(
		m,
		"BleacherGlow",
		Vector3.new(bl.x1 - bl.x0, 0.2, 0.8),
		CFrame.new((bl.x0 + bl.x1) / 2, bl.rise * bl.rows + 2.3, backZ),
		C.Gold,
		trim(Enum.Material.Neon)
	)
	return m
end

---------------------------------------------------------------------------
-- Round logic
---------------------------------------------------------------------------

local function onFloor(pos: Vector3): boolean
	return GroveLayout.inRect(RECT, pos.X, pos.Z) and pos.Y > R.top + 1 and pos.Y < R.top + 14
end

-- Out if the root dropped below the floor or left the floor area.
local function fellOff(pos: Vector3): boolean
	return pos.Y < R.top - 1.2 or not GroveLayout.inRect(RECT, pos.X, pos.Z, 0.2)
end

local function setTilesSolid()
	for i, t in tiles do
		t.Transparency = 0
		t.CanCollide = true
		t.Material = Enum.Material.SmoothPlastic
		t.Color = ColorRush.COLORS[tileColor[i]].color
	end
end

local function shuffleTiles(rng: Random)
	local n = #ColorRush.COLORS
	local bag = {}
	for i = 1, #tiles do
		bag[i] = (i - 1) % n + 1
	end
	for i = #bag, 2, -1 do
		local j = rng:NextInteger(1, i)
		bag[i], bag[j] = bag[j], bag[i]
	end
	for i = 1, #tiles do
		tileColor[i] = bag[i]
	end
	setTilesSolid()
end

local function highlight(called: number)
	for i, t in tiles do
		if tileColor[i] == called then
			t.Material = Enum.Material.Neon
		end
	end
end

local function drop(called: number)
	for i, t in tiles do
		if tileColor[i] ~= called then
			t.CanCollide = false
			t.Transparency = 0.82
		end
	end
end

local function setBoard(main: string, sub: string, mainColor: Color3?)
	for _, l in boardLabels.main do
		if l.Text ~= main then
			l.Text = main
		end
		l.TextColor3 = mainColor or C.White
	end
	for _, l in boardLabels.sub do
		if l.Text ~= sub then
			l.Text = sub
		end
	end
end

local function clockText(seconds: number): string
	local s = math.max(0, math.ceil(seconds))
	return string.format("%d:%02d", s // 60, s % 60)
end

function ColorRush.start(ctx: Context)
	if #tiles == 0 then
		-- Built in an earlier server session object: find the tiles again.
		local root = workspace:FindFirstChild("BrightvilleGames")
		local m = root and root:FindFirstChild("ColorRush")
		if not m then
			return
		end
		for _, d in m:GetChildren() do
			if d:IsA("BasePart") and d.Name == "Tile" then
				table.insert(tiles, d)
				table.insert(tileColor, 1)
			end
		end
		local board = m:FindFirstChild("Scoreboard")
		if board then
			for _, d in board:GetDescendants() do
				if d:IsA("TextLabel") and d.Name == "Main" then
					table.insert(boardLabels.main, d)
				elseif d:IsA("TextLabel") and d.Name == "Sub" then
					table.insert(boardLabels.sub, d)
				end
			end
		end
	end

	local rng = Random.new()
	local lastReward: { [Player]: number } = {}
	local nextStart = ctx.now() + ColorRush.FIRST_ROUND
	local phase = "idle"
	local resultText = ""

	local function setPhase(name: string, endsAt: number, extra: { [string]: any }?)
		phase = name
		ctx.setAttr("RushPhase", name)
		ctx.setAttr("RushEndsAt", endsAt)
		for k, v in extra or {} do
			ctx.setAttr(k, v)
		end
	end

	-- Scoreboard between rounds (the round itself sets it directly).
	task.spawn(function()
		while true do
			if phase == "idle" or phase == "soon" then
				local left = nextStart - ctx.now()
				if phase == "soon" then
					setBoard(
						string.format("Starting in %d", math.max(0, math.ceil(left))),
						"Hop on the floor now!",
						C.Gold
					)
				else
					local sub = if resultText ~= "" then resultText else "Stand on the color floor to join"
					setBoard("Next round " .. clockText(left), sub)
				end
			end
			task.wait(0.5)
		end
	end)

	local function reward(player: Player, won: boolean)
		if player.Parent ~= Players then
			return
		end
		local now = ctx.now()
		if lastReward[player] and now - lastReward[player] < ColorRush.MIN_REWARD_GAP then
			return
		end
		lastReward[player] = now
		ctx.grant(player, ColorRush.PLAY_REWARD, "Color Rush")
		if won then
			ctx.grant(player, ColorRush.WIN_REWARD, "Color Rush win")
		end
	end

	local function runRound()
		local alive: { [Player]: boolean } = {}
		local count = 0
		for _, player in Players:GetPlayers() do
			local root = ctx.rootOf(player)
			if root and onFloor(root.Position) then
				alive[player] = true
				count += 1
			end
		end
		if count == 0 then
			resultText = "Nobody joined - be first next time!"
			return
		end
		local entrants: { Player } = {}
		for player in alive do
			table.insert(entrants, player)
			ctx.fire(player, "rushJoined", { players = count })
		end
		local left = count

		local function check()
			for player in alive do
				local root = ctx.rootOf(player)
				if player.Parent ~= Players or not root or fellOff(root.Position) then
					alive[player] = nil
					left -= 1
					ctx.fire(player, "rushOut", { left = left })
				end
			end
			ctx.setAttr("RushAlive", left)
		end
		local function waitChecking(seconds: number)
			local stop = ctx.now() + seconds
			while ctx.now() < stop do
				task.wait(0.1)
				check()
			end
		end

		ctx.setAttr("RushPlayers", count)
		ctx.setAttr("RushAlive", left)
		ctx.setAttr("RushBeats", ColorRush.BEATS)
		for beat = 1, ColorRush.BEATS do
			local called = rng:NextInteger(1, #ColorRush.COLORS)
			local info = ColorRush.COLORS[called]
			shuffleTiles(rng)
			highlight(called)
			local callTime = ColorRush.callTime(beat)
			setPhase(
				"call",
				ctx.now() + callTime,
				{ RushBeat = beat, RushColor = info.name, RushColorValue = info.color }
			)
			setBoard(info.name .. "!", string.format("Beat %d/%d  -  %d left", beat, ColorRush.BEATS, left), info.color)
			waitChecking(callTime)
			drop(called)
			setPhase("drop", ctx.now() + ColorRush.DROP_TIME)
			waitChecking(ColorRush.DROP_TIME)
			setTilesSolid()
			check()
			if left == 0 or (count >= 2 and left <= 1) then
				break
			end
			if beat < ColorRush.BEATS then
				setPhase("rest", ctx.now() + ColorRush.REST_TIME)
				setBoard("Nice!", string.format("%d still standing", left))
				waitChecking(ColorRush.REST_TIME)
				if left == 0 or (count >= 2 and left <= 1) then
					break
				end
			end
		end
		setTilesSolid()

		local winners: { Player } = {}
		for player in alive do
			table.insert(winners, player)
		end
		local names = {}
		for _, w in winners do
			table.insert(names, w.DisplayName)
		end
		if #winners == 0 then
			resultText = "Everyone fell - great try!"
		elseif #winners == 1 then
			resultText = "Winner: " .. names[1]
		else
			resultText = string.format("%d winners!", #winners)
		end
		setBoard(if #winners > 0 then "WINNER!" else "Round over", resultText, C.Gold)
		ctx.fireAll("rushEnd", { winners = names })
		for _, player in entrants do
			local won = alive[player] == true
			pcall(reward, player, won)
			if won then
				ctx.fire(player, "rushWin", { count = #winners })
			end
		end
		if #winners > 0 and ctx.sound then
			ctx.sound:Play()
		end
		task.wait(3)
	end

	task.spawn(function()
		while true do
			setPhase("idle", nextStart)
			while ctx.now() < nextStart - ColorRush.WARN_BEFORE do
				task.wait(0.5)
			end
			setPhase("soon", nextStart)
			ctx.fireAll("announce", { text = "Color Rush in 10s!", sub = "Stand on the color floor in Game Grove" })
			while ctx.now() < nextStart do
				task.wait(0.2)
			end
			local started = ctx.now()
			local ok, err = pcall(runRound)
			if not ok then
				warn("[ColorRush] round error: " .. tostring(err))
				setTilesSolid()
			end
			nextStart = math.max(started + ColorRush.ROUND_EVERY, ctx.now() + 30)
		end
	end)

	Players.PlayerRemoving:Connect(function(player)
		lastReward[player] = nil
	end)
end

return ColorRush
