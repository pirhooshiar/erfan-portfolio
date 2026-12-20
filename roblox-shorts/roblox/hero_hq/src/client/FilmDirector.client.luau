--[[
	FilmDirector (client)
	---------------------
	Keyboard control for the scripted film scenes of Part 1 (hero series).
	Does nothing unless you are in Roblox Studio, or you are the owner in the
	live game (FilmConfig.mayDirect). The server checks this again on every
	remote call.

	Keys:
	  F1            Director panel on / off (hidden while a scene plays)
	  1-9, 0        scenes 1-10
	  Shift+1..9    scenes 11-19
	  R             replay the last scene
	  Esc / Backspace  stop (Esc also opens the Roblox menu, which stops too)
	  F2            auto-run every scene in story order, with exactly 2.0 s of
	                full black before, between and after the scenes
	                (press F2 again to stop)
	  C             3-second countdown before single scenes on / off (default on)

	The scenes run on this client only (ScenePlayer); the server is told
	"begin" / "finish" so it can set workspace "FilmScene" for the rest of the
	world (and hold the Ferris wheel for wheel scenes).
]]

local GuiService = game:GetService("GuiService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local UserInputService = game:GetService("UserInputService")

local player = Players.LocalPlayer
local FilmSet = ReplicatedStorage:WaitForChild("FilmSet")
local FilmConfig = require(FilmSet:WaitForChild("FilmConfig"))

if not FilmConfig.mayDirect(player.UserId, RunService:IsStudio()) then
	return
end

local CameraRig = require(FilmSet:WaitForChild("CameraRig"))
local CleanFrame = require(FilmSet:WaitForChild("CleanFrame"))
local Actors = require(FilmSet:WaitForChild("Actors"))
local ScenePlayer = require(FilmSet:WaitForChild("ScenePlayer"))
local Scenes = require(FilmSet:WaitForChild("Scenes"))

---------------------------------------------------------------------------
-- Server handshake
---------------------------------------------------------------------------

local remotes = ReplicatedStorage:WaitForChild(FilmConfig.REMOTE_FOLDER, 60)
if not remotes then
	warn("[FilmDirector] No FilmRemotes. Is FilmService started in Main.server.luau?")
	return
end
local request = remotes:WaitForChild(FilmConfig.REQUEST_NAME) :: RemoteFunction
local signal = remotes:WaitForChild(FilmConfig.SIGNAL_NAME) :: RemoteEvent

local okCall, granted, reason = pcall(function()
	return request:InvokeServer("prepare")
end)
if not okCall or granted ~= true then
	warn("[FilmDirector] Server said no: " .. tostring(if okCall then reason else granted))
	return
end
local templates = ReplicatedStorage:WaitForChild(FilmConfig.TEMPLATE_FOLDER, 30)
if templates then
	local waited = 0
	while templates:GetAttribute("Ready") ~= true and waited < 30 do
		waited += task.wait(0.2)
	end
end

CameraRig.liveAllowed = true -- the server has confirmed this player may direct
task.spawn(Actors.preload) -- warm the animations so the first scene starts on time

---------------------------------------------------------------------------
-- GUI
---------------------------------------------------------------------------

local gui = Instance.new("ScreenGui")
gui.Name = FilmConfig.DIRECTOR_GUI
gui.ResetOnSpawn = false
gui.IgnoreGuiInset = true
gui.DisplayOrder = 1000
gui.ZIndexBehavior = Enum.ZIndexBehavior.Sibling

-- Full black frame for the F2 gaps (pure black, covers the whole screen).
local black = Instance.new("Frame")
black.Name = "Black"
black.Size = UDim2.fromScale(1, 1)
black.BackgroundColor3 = Color3.new(0, 0, 0)
black.BackgroundTransparency = 0
black.BorderSizePixel = 0
black.ZIndex = 100
black.Visible = false
black.Parent = gui

-- Countdown digits (gone before the shot starts).
local countdown = Instance.new("TextLabel")
countdown.Name = "Countdown"
countdown.AnchorPoint = Vector2.new(0.5, 0.5)
countdown.Position = UDim2.fromScale(0.5, 0.5)
countdown.Size = UDim2.fromScale(0.3, 0.3)
countdown.BackgroundTransparency = 1
countdown.Font = Enum.Font.GothamBlack
countdown.TextScaled = true
countdown.TextColor3 = Color3.new(1, 1, 1)
countdown.TextStrokeTransparency = 0.2
countdown.ZIndex = 90
countdown.Visible = false
countdown.Parent = gui

-- Faint 9:16 guide (only while the panel is open).
local guide = Instance.new("Frame")
guide.Name = "Guide916"
guide.AnchorPoint = Vector2.new(0.5, 0.5)
guide.Position = UDim2.fromScale(0.5, 0.5)
guide.Size = UDim2.fromScale(1, 1)
guide.BackgroundTransparency = 1
guide.Visible = false
guide.Parent = gui
local aspect = Instance.new("UIAspectRatioConstraint")
aspect.AspectRatio = 9 / 16
aspect.AspectType = Enum.AspectType.FitWithinMaxSize
aspect.DominantAxis = Enum.DominantAxis.Height
aspect.Parent = guide
local guideStroke = Instance.new("UIStroke")
guideStroke.Color = Color3.new(1, 1, 1)
guideStroke.Transparency = 0.7
guideStroke.Thickness = 1
guideStroke.Parent = guide

-- Panel.
local panel = Instance.new("Frame")
panel.Name = "Panel"
panel.Position = UDim2.fromOffset(12, 12)
panel.Size = UDim2.fromOffset(430, 0)
panel.AutomaticSize = Enum.AutomaticSize.Y
panel.BackgroundColor3 = Color3.fromRGB(20, 24, 34)
panel.BackgroundTransparency = 0.15
panel.BorderSizePixel = 0
panel.Visible = false
panel.ZIndex = 50
panel.Parent = gui
local corner = Instance.new("UICorner")
corner.CornerRadius = UDim.new(0, 8)
corner.Parent = panel
local padding = Instance.new("UIPadding")
padding.PaddingTop = UDim.new(0, 8)
padding.PaddingBottom = UDim.new(0, 8)
padding.PaddingLeft = UDim.new(0, 10)
padding.PaddingRight = UDim.new(0, 10)
padding.Parent = panel
local listLayout = Instance.new("UIListLayout")
listLayout.Padding = UDim.new(0, 2)
listLayout.SortOrder = Enum.SortOrder.LayoutOrder
listLayout.Parent = panel

local order = 0
local function label(text: string, size: number?, color: Color3?): TextLabel
	order += 1
	local l = Instance.new("TextLabel")
	l.LayoutOrder = order
	l.Size = UDim2.new(1, 0, 0, size or 16)
	l.BackgroundTransparency = 1
	l.Font = Enum.Font.GothamMedium
	l.TextSize = (size or 16) - 3
	l.TextXAlignment = Enum.TextXAlignment.Left
	l.TextColor3 = color or Color3.fromRGB(220, 226, 240)
	l.TextTruncate = Enum.TextTruncate.AtEnd
	l.Text = text
	l.ZIndex = 51
	l.Parent = panel
	return l
end

local function button(text: string, onClick: () -> ()): TextButton
	order += 1
	local b = Instance.new("TextButton")
	b.LayoutOrder = order
	b.Size = UDim2.new(1, 0, 0, 20)
	b.BackgroundColor3 = Color3.fromRGB(40, 48, 66)
	b.BackgroundTransparency = 0.2
	b.BorderSizePixel = 0
	b.AutoButtonColor = true
	b.Font = Enum.Font.Gotham
	b.TextSize = 13
	b.TextXAlignment = Enum.TextXAlignment.Left
	b.TextColor3 = Color3.fromRGB(235, 238, 245)
	b.TextTruncate = Enum.TextTruncate.AtEnd
	b.Text = text
	b.ZIndex = 51
	b.Parent = panel
	b.Activated:Connect(onClick)
	return b
end

gui.Parent = player:WaitForChild("PlayerGui")

---------------------------------------------------------------------------
-- State
---------------------------------------------------------------------------

local busy = false
local autoRunning = false
local stopRequested = false
local countdownOn = true
local panelWanted = false
local lastIndex: number? = nil

local statusLabel: TextLabel
local countdownButton: TextButton

local function refreshPanel()
	panel.Visible = panelWanted and not busy
	guide.Visible = panel.Visible
	if countdownButton then
		countdownButton.Text = "  [C] Countdown before single scenes: " .. (if countdownOn then "ON" else "OFF")
	end
end

local function setStatus(text: string)
	if statusLabel then
		statusLabel.Text = text
	end
end

-- Waits for real seconds, frame by frame. Returns false if a stop came in.
local function waitSeconds(seconds: number): boolean
	local t0 = os.clock()
	while os.clock() - t0 < seconds do
		if stopRequested then
			return false
		end
		RunService.RenderStepped:Wait()
	end
	return not stopRequested
end

local function sendBegin(scene: any, seconds: number)
	pcall(function()
		signal:FireServer("begin", { scene = scene.id, seconds = seconds, wheel = scene.wheel == true })
	end)
end

local function sendFinish()
	pcall(function()
		signal:FireServer("finish")
	end)
end

---------------------------------------------------------------------------
-- Single scene
---------------------------------------------------------------------------

local function playSingle(index: number)
	local scene = Scenes.list[index]
	if busy or not scene then
		return
	end
	busy = true
	stopRequested = false
	lastIndex = index
	refreshPanel()

	local lead = if countdownOn then FilmConfig.COUNTDOWN_SECONDS else 0
	sendBegin(scene, lead + scene.duration)
	local ok, err = pcall(function()
		local ctx = ScenePlayer.prepare(scene) -- clean frame, camera on the first frame
		if lead > 0 then
			countdown.Visible = true
			for n = lead, 1, -1 do
				countdown.Text = tostring(n)
				if not waitSeconds(1) then
					break
				end
			end
			countdown.Visible = false
		end
		if not stopRequested then
			ScenePlayer.run(ctx)
		end
		ScenePlayer.cleanup(ctx)
	end)
	countdown.Visible = false
	if not ok then
		warn("[FilmDirector] " .. scene.id .. " failed: " .. tostring(err))
		pcall(ScenePlayer.abort)
	end
	sendFinish()
	setStatus(if ok then "Last: " .. scene.id else "Error in " .. scene.id .. " (see Output)")
	busy = false
	refreshPanel()
end

---------------------------------------------------------------------------
-- F2 auto-run
---------------------------------------------------------------------------

local function autoRun()
	if busy then
		return
	end
	busy = true
	autoRunning = true
	stopRequested = false
	refreshPanel()

	CleanFrame.enter() -- held for the whole run, so the gaps stay clean
	black.Visible = true
	local gapStart = os.clock()
	local started = os.clock()

	for _, scene in Scenes.list do
		if stopRequested then
			break
		end
		-- Build the next scene behind the black frame...
		sendBegin(scene, FilmConfig.GAP_SECONDS + scene.duration)
		local okPrep, ctx = pcall(ScenePlayer.prepare, scene)
		if not okPrep then
			warn("[FilmDirector] " .. scene.id .. " setup failed: " .. tostring(ctx))
			pcall(ScenePlayer.abort)
			continue -- stay on black; the next scene gets the same gap
		end
		-- ...and keep the black up for exactly GAP_SECONDS.
		local built = os.clock() - gapStart
		if built > FilmConfig.GAP_SECONDS then
			warn(string.format("[FilmDirector] %s took %.2f s to build; gap is longer than 2.0 s", scene.id, built))
		end
		while os.clock() - gapStart < FilmConfig.GAP_SECONDS and not stopRequested do
			RunService.RenderStepped:Wait()
		end
		if stopRequested then
			pcall(ScenePlayer.cleanup, ctx)
			break
		end
		black.Visible = false
		local okRun, err = pcall(ScenePlayer.run, ctx)
		black.Visible = true -- cut to black on the scene's last frame
		gapStart = os.clock()
		if not okRun then
			warn("[FilmDirector] " .. scene.id .. " failed: " .. tostring(err))
		end
		pcall(ScenePlayer.cleanup, ctx)
	end

	-- Trailing gap, so the last scene also ends on a 2.0 s black.
	if not stopRequested then
		while os.clock() - gapStart < FilmConfig.GAP_SECONDS do
			RunService.RenderStepped:Wait()
		end
	end
	black.Visible = false
	CleanFrame.exit()
	sendFinish()
	setStatus(
		string.format("Auto-run %s after %.1f s", if stopRequested then "stopped" else "done", os.clock() - started)
	)
	autoRunning = false
	busy = false
	refreshPanel()
end

local function stopAll()
	if busy then
		stopRequested = true
		ScenePlayer.stop()
	end
end

---------------------------------------------------------------------------
-- Panel content
---------------------------------------------------------------------------

label("FILM DIRECTOR  -  Part 1", 20, Color3.fromRGB(255, 214, 90))
label("F1 panel  |  R replay  |  Esc/Backspace stop  |  F2 auto-run", 16, Color3.fromRGB(160, 170, 190))
for i, scene in Scenes.list do
	local key = Scenes.KEYS[i] or "-"
	button(string.format("  %-8s %-8s %3ds  %s", key, scene.id, scene.duration, scene.title or ""), function()
		task.spawn(playSingle, i)
	end)
end
countdownButton = button("", function()
	countdownOn = not countdownOn
	refreshPanel()
end)
button(
	string.format(
		"  [F2] Auto-run all: %d s (%d s of scenes + %d x %.1f s black)",
		math.round(Scenes.autoRunSeconds()),
		Scenes.totalSeconds(),
		#Scenes.list + 1,
		FilmConfig.GAP_SECONDS
	),
	function()
		task.spawn(autoRun)
	end
)
statusLabel = label("Ready.", 16, Color3.fromRGB(150, 220, 160))
refreshPanel()

---------------------------------------------------------------------------
-- Keys
---------------------------------------------------------------------------

local NUMBER_KEYS: { [Enum.KeyCode]: number } = {
	[Enum.KeyCode.One] = 1,
	[Enum.KeyCode.Two] = 2,
	[Enum.KeyCode.Three] = 3,
	[Enum.KeyCode.Four] = 4,
	[Enum.KeyCode.Five] = 5,
	[Enum.KeyCode.Six] = 6,
	[Enum.KeyCode.Seven] = 7,
	[Enum.KeyCode.Eight] = 8,
	[Enum.KeyCode.Nine] = 9,
	[Enum.KeyCode.Zero] = 10,
	[Enum.KeyCode.KeypadOne] = 1,
	[Enum.KeyCode.KeypadTwo] = 2,
	[Enum.KeyCode.KeypadThree] = 3,
	[Enum.KeyCode.KeypadFour] = 4,
	[Enum.KeyCode.KeypadFive] = 5,
	[Enum.KeyCode.KeypadSix] = 6,
	[Enum.KeyCode.KeypadSeven] = 7,
	[Enum.KeyCode.KeypadEight] = 8,
	[Enum.KeyCode.KeypadNine] = 9,
	[Enum.KeyCode.KeypadZero] = 10,
}

local function shiftDown(): boolean
	return UserInputService:IsKeyDown(Enum.KeyCode.LeftShift) or UserInputService:IsKeyDown(Enum.KeyCode.RightShift)
end

UserInputService.InputBegan:Connect(function(input: InputObject, _processed: boolean)
	if input.UserInputType ~= Enum.UserInputType.Keyboard then
		return
	end
	-- Number keys can be marked "processed" by the Roblox hotbar, so only a
	-- focused text box blocks the director keys.
	if UserInputService:GetFocusedTextBox() then
		return
	end
	local key = input.KeyCode
	if key == Enum.KeyCode.F1 then
		panelWanted = not panelWanted
		refreshPanel()
	elseif key == Enum.KeyCode.F2 then
		if autoRunning then
			stopAll()
		else
			task.spawn(autoRun)
		end
	elseif key == Enum.KeyCode.Escape or key == Enum.KeyCode.Backspace then
		stopAll()
	elseif key == Enum.KeyCode.R then
		if lastIndex then
			task.spawn(playSingle, lastIndex)
		end
	elseif key == Enum.KeyCode.C then
		if not busy then
			countdownOn = not countdownOn
			refreshPanel()
		end
	else
		local n = NUMBER_KEYS[key]
		if n then
			local index = if shiftDown() then (if n <= 9 then n + 10 else nil) else n
			if index then
				task.spawn(playSingle, index)
			end
		end
	end
end)

-- The Roblox menu (Esc) stops a scene too.
GuiService.MenuOpened:Connect(stopAll)

-- Safety: if this script's player leaves mid-scene, the server resets on its own.
print(
	string.format(
		"[FilmDirector] Ready: %d scenes, F2 run %.0f s. F1 for the panel.",
		#Scenes.list,
		Scenes.autoRunSeconds()
	)
)
