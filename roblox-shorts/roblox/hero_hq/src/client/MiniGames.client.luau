--[[
	MiniGames (client) - Game Grove UI
	----------------------------------
	A small ScreenGui of its own, along the bottom of the screen:
	  * a Color Rush pill (next round / called color / countdown), shown in
	    Game Grove or while you're in a round,
	  * a banner for announcements and results,
	  * a running timer for the Hedge Maze and Lily-pad Hop.

	It only listens: the server decides everything (who's in, who fell,
	times and Glow). Color Rush state comes from attributes on
	ReplicatedStorage.Remotes.MiniGames; personal events come through it.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer

local shared = ReplicatedStorage:WaitForChild("Shared", 30)
local remotes = ReplicatedStorage:WaitForChild("Remotes", 30)
local remote = remotes and remotes:WaitForChild("MiniGames", 60)
if not (shared and remote and remote:IsA("RemoteEvent")) then
	return
end
local event = remote :: RemoteEvent

local Zones = require(shared:WaitForChild("Zones") :: ModuleScript) :: any
local zone = Zones.byId and Zones.byId.GameGrove
local GROVE_RECT: { number } = if zone then zone.rect else { -370, -200, -175, 55 }

local GOLD = Color3.fromRGB(255, 196, 46)
local DARK = Color3.fromRGB(40, 42, 54)
local WHITE = Color3.fromRGB(248, 248, 248)
local SOFT = Color3.fromRGB(150, 205, 250)
local GREEN = Color3.fromRGB(120, 210, 90)

---------------------------------------------------------------------------
-- GUI
---------------------------------------------------------------------------

local gui = Instance.new("ScreenGui")
gui.Name = "MiniGamesGui"
gui.ResetOnSpawn = false
gui.DisplayOrder = 4
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

local function corner(parent: Instance, radius: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, radius)
	c.Parent = parent
end

local function stroke(parent: Instance, color: Color3, thickness: number)
	local s = Instance.new("UIStroke")
	s.Color = color
	s.Thickness = thickness
	s.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	s.Parent = parent
end

local function text(parent: Instance, name: string, size: UDim2, pos: UDim2, color: Color3): TextLabel
	local l = Instance.new("TextLabel")
	l.Name = name
	l.BackgroundTransparency = 1
	l.Size = size
	l.Position = pos
	l.Font = Enum.Font.FredokaOne
	l.TextScaled = true
	l.TextColor3 = color
	l.Text = ""
	l.Parent = parent
	return l
end

-- Color Rush pill.
local pill = Instance.new("Frame")
pill.Name = "RushPill"
pill.AnchorPoint = Vector2.new(0.5, 1)
pill.Position = UDim2.new(0.5, 0, 1, -92)
pill.Size = UDim2.fromOffset(340, 44)
pill.BackgroundColor3 = DARK
pill.BackgroundTransparency = 0.15
pill.Visible = false
pill.Parent = gui
corner(pill, 22)
local pillStroke = Instance.new("UIStroke")
pillStroke.Color = GOLD
pillStroke.Thickness = 2
pillStroke.Parent = pill

local swatch = Instance.new("Frame")
swatch.Name = "Swatch"
swatch.AnchorPoint = Vector2.new(0, 0.5)
swatch.Position = UDim2.new(0, 8, 0.5, 0)
swatch.Size = UDim2.fromOffset(30, 30)
swatch.BackgroundColor3 = GOLD
swatch.Parent = pill
corner(swatch, 15)
stroke(swatch, WHITE, 2)

local pillText = text(pill, "Label", UDim2.new(1, -54, 0.72, 0), UDim2.new(0, 46, 0.14, 0), WHITE)
pillText.TextXAlignment = Enum.TextXAlignment.Left

-- Run timer (maze / pond).
local timer = text(gui, "RunTimer", UDim2.fromOffset(260, 34), UDim2.new(0.5, -130, 1, -176), WHITE)
timer.BackgroundTransparency = 0.25
timer.BackgroundColor3 = DARK
timer.Visible = false
corner(timer, 12)
local timerPad = Instance.new("UIPadding")
timerPad.PaddingTop = UDim.new(0, 4)
timerPad.PaddingBottom = UDim.new(0, 4)
timerPad.Parent = timer

-- Banner.
local banner = Instance.new("Frame")
banner.Name = "Banner"
banner.AnchorPoint = Vector2.new(0.5, 1)
banner.Position = UDim2.new(0.5, 0, 1, -218)
banner.Size = UDim2.fromOffset(460, 74)
banner.BackgroundColor3 = DARK
banner.BackgroundTransparency = 0.1
banner.Visible = false
banner.Parent = gui
corner(banner, 16)
local bannerStroke = Instance.new("UIStroke")
bannerStroke.Color = GOLD
bannerStroke.Thickness = 3
bannerStroke.Parent = banner
local bannerSize = Instance.new("UIScale")
bannerSize.Parent = banner
local bannerTitle = text(banner, "Title", UDim2.new(0.94, 0, 0.56, 0), UDim2.new(0.03, 0, 0.06, 0), GOLD)
local bannerSub = text(banner, "Sub", UDim2.new(0.94, 0, 0.3, 0), UDim2.new(0.03, 0, 0.64, 0), WHITE)

-- Keep it narrow on small screens.
local maxWidth = Instance.new("UISizeConstraint")
maxWidth.MaxSize = Vector2.new(460, 74)
maxWidth.Parent = banner

gui.Parent = player:WaitForChild("PlayerGui")

---------------------------------------------------------------------------
-- Helpers
---------------------------------------------------------------------------

local bannerToken = 0
local function showBanner(title: string, sub: string?, color: Color3?, seconds: number?)
	bannerToken += 1
	local token = bannerToken
	bannerTitle.Text = title
	bannerTitle.TextColor3 = color or GOLD
	bannerStroke.Color = color or GOLD
	bannerSub.Text = sub or ""
	banner.Visible = true
	bannerSize.Scale = 0.7
	TweenService:Create(bannerSize, TweenInfo.new(0.25, Enum.EasingStyle.Back, Enum.EasingDirection.Out), { Scale = 1 })
		:Play()
	task.delay(seconds or 3.5, function()
		if token == bannerToken then
			banner.Visible = false
		end
	end)
end

local function rootPos(): Vector3?
	local character = player.Character
	local hrp = character and character:FindFirstChild("HumanoidRootPart")
	if hrp and hrp:IsA("BasePart") then
		return hrp.Position
	end
	return nil
end

local function inGrove(): boolean
	local p = rootPos()
	if not p then
		return false
	end
	local r = GROVE_RECT
	return p.X >= r[1] - 20 and p.X <= r[2] + 20 and p.Z >= r[3] - 20 and p.Z <= r[4] + 20
end

local function fmtTime(seconds: number): string
	if seconds >= 60 then
		return string.format("%d:%04.1f", seconds // 60, seconds % 60)
	end
	return string.format("%.1fs", seconds)
end

local function rewardLine(payload: any): string
	local best = if type(payload.best) == "number" then "Best " .. fmtTime(payload.best) else ""
	if payload.newBest then
		best = "New best!"
	end
	if type(payload.glow) == "number" and payload.glow > 0 then
		return string.format("+%d Glow  -  %s", payload.glow, best)
	elseif type(payload.wait) == "number" and payload.wait > 1 then
		return string.format("%s  -  Glow again in %d min", best, math.ceil(payload.wait / 60))
	end
	return best
end

---------------------------------------------------------------------------
-- Run timer
---------------------------------------------------------------------------

local timerLabel = ""
local timerStart: number? = nil

local function startTimer(label: string)
	timerLabel = label
	timerStart = os.clock()
	timer.Visible = true
end

local function stopTimer(finalText: string?)
	timerStart = nil
	if finalText then
		timer.Text = finalText
		task.delay(4, function()
			if timerStart == nil then
				timer.Visible = false
			end
		end)
	else
		timer.Visible = false
	end
end

---------------------------------------------------------------------------
-- Events from the server
---------------------------------------------------------------------------

local inRound = false

local handlers: { [string]: (any) -> () } = {
	announce = function(p)
		if type(p) == "table" and type(p.text) == "string" then
			showBanner(p.text, if type(p.sub) == "string" then p.sub else nil, GOLD, 5)
		end
	end,
	rushJoined = function()
		inRound = true
		showBanner("You're in!", "Stand on the color that gets called", GREEN, 3)
	end,
	rushOut = function()
		inRound = false
		showBanner("Out this round!", "Walk up the ramp for the next one", SOFT, 3.5)
	end,
	rushWin = function()
		inRound = false
		showBanner("YOU WIN COLOR RUSH!", "Amazing balance, hero!", GOLD, 5)
	end,
	rushEnd = function(p)
		inRound = false
		if not inGrove() or type(p) ~= "table" or type(p.winners) ~= "table" then
			return
		end
		local n = #p.winners
		if n == 0 then
			showBanner("Round over", "Everyone fell - great try!", SOFT, 3.5)
		elseif n == 1 and type(p.winners[1]) == "string" then
			showBanner("Color Rush winner", p.winners[1], GOLD, 3.5)
		else
			showBanner("Color Rush", string.format("%d winners!", n), GOLD, 3.5)
		end
	end,
	mazeStart = function()
		startTimer("Maze time")
	end,
	mazeCancel = function()
		stopTimer()
	end,
	mazeDone = function(p)
		if type(p) ~= "table" or type(p.time) ~= "number" then
			return
		end
		stopTimer("Maze time " .. fmtTime(p.time))
		showBanner("Trophy found!  " .. fmtTime(p.time), rewardLine(p), GOLD, 5)
	end,
	hopReady = function()
		stopTimer()
		showBanner("Ready?", "Hop onto the first lily pad to start", GREEN, 2.5)
	end,
	hopStart = function()
		startTimer("Hop time")
	end,
	hopSplash = function()
		stopTimer()
		showBanner("Splash!", "Back to the dock and try again", SOFT, 2.5)
	end,
	hopCancel = function()
		stopTimer()
	end,
	hopDone = function(p)
		if type(p) ~= "table" or type(p.time) ~= "number" then
			return
		end
		stopTimer("Hop time " .. fmtTime(p.time))
		showBanner("Island reached!  " .. fmtTime(p.time), rewardLine(p), GOLD, 5)
	end,
}

event.OnClientEvent:Connect(function(kind: any, payload: any)
	local h = type(kind) == "string" and handlers[kind]
	if h then
		h(payload)
	end
end)

---------------------------------------------------------------------------
-- Pill + timer refresh
---------------------------------------------------------------------------

local function attr(name: string): any
	return event:GetAttribute(name)
end

task.spawn(function()
	while true do
		task.wait(0.1)
		if timerStart then
			timer.Text = string.format("%s  %s", timerLabel, fmtTime(os.clock() - timerStart))
		end

		local phase = attr("RushPhase")
		local show = type(phase) == "string" and (inRound or inGrove())
		pill.Visible = show
		if show then
			local endsAt = attr("RushEndsAt")
			local left = if type(endsAt) == "number" then math.max(0, endsAt - workspace:GetServerTimeNow()) else 0
			local secs = math.ceil(left)
			local colorName = attr("RushColor")
			local colorValue = attr("RushColorValue")
			if phase == "call" and type(colorName) == "string" then
				swatch.BackgroundColor3 = if typeof(colorValue) == "Color3" then colorValue else GOLD
				pillText.Text = string.format("Stand on %s!   %d", colorName, secs)
				pillStroke.Color = swatch.BackgroundColor3
			elseif phase == "drop" then
				pillText.Text = "Hold on!"
			elseif phase == "rest" then
				pillText.Text = string.format(
					"Beat %d/%d  -  %d left",
					attr("RushBeat") or 0,
					attr("RushBeats") or 0,
					attr("RushAlive") or 0
				)
				swatch.BackgroundColor3 = GOLD
				pillStroke.Color = GOLD
			elseif phase == "soon" then
				pillText.Text = string.format("Color Rush in %d - hop on the floor!", secs)
				swatch.BackgroundColor3 = GOLD
				pillStroke.Color = GOLD
			else
				pillText.Text = string.format("Color Rush  -  next round %d:%02d", secs // 60, secs % 60)
				swatch.BackgroundColor3 = GOLD
				pillStroke.Color = GOLD
			end
		end
	end
end)
