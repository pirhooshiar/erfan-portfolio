--[[
	City (client)
	-------------
	The local side of src/server/city/:

	  * Smooth day/night: runs the server's 20-minute clock every frame
	    (workspace attributes CityDayT0 ...) and softens the night colours.
	  * Night sparkle: the Ferris wheel bulbs chase at night.
	  * Dance stage: floor tiles and speaker rings pulse (Neon at night).
	  * Trampolines ("Trampoline" tag) bounce you; the gym slide ("Slide" tag)
	    glides you down. Only your own character is moved.
	  * Buttons (top right): DANCE (Roblox's own default emotes + the built-in
	    emote wheel), MUSIC on/off (mutes the plaza/stage music for you only),
	    INVITE (Roblox's own friend invite screen).
	  * A "your friend is here" note when a Roblox friend joins.
	  * A quick-start arrow from the spawn to the first Cheer Star, shown once
	    until you grab any star (or after 150 seconds).

	No custom chat, no typed text, nothing sent to the server.
]]

local CollectionService = game:GetService("CollectionService")
local GuiService = game:GetService("GuiService")
local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local SocialService = game:GetService("SocialService")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local Shared = ReplicatedStorage:WaitForChild("Shared")
local QuestSpots = require(Shared:WaitForChild("QuestSpots"))

local V = Vector3.new

local function filming(): boolean
	return workspace:GetAttribute("FilmScene") == true
end

---------------------------------------------------------------------------
-- Day / night (same maths as src/server/city/DayNight.luau)
---------------------------------------------------------------------------

local DAY_AMBIENT = Color3.fromRGB(104, 104, 120)
local DAY_OUTDOOR = Color3.fromRGB(140, 140, 160)
local NIGHT_AMBIENT = Color3.fromRGB(72, 78, 112)
local NIGHT_OUTDOOR = Color3.fromRGB(100, 108, 152)

local function dayClock(): number?
	local t0 = workspace:GetAttribute("CityDayT0")
	local L = workspace:GetAttribute("CityDayLength")
	local D = workspace:GetAttribute("CityDaySeconds")
	local dawn = workspace:GetAttribute("CityDawn")
	local dusk = workspace:GetAttribute("CityDusk")
	if type(t0) ~= "number" or type(L) ~= "number" or type(D) ~= "number" then
		return nil
	end
	if type(dawn) ~= "number" or type(dusk) ~= "number" or L <= D or D <= 0 then
		return nil
	end
	local t = (workspace:GetServerTimeNow() - t0) % L
	if t < D then
		return dawn + (dusk - dawn) * t / D
	end
	return (dusk + (24 - dusk + dawn) * (t - D) / (L - D)) % 24
end

local function isNight(clock: number): boolean
	return clock >= 18 or clock < 6.3
end

-- 0 by day, 1 at night, fading over an hour at dusk and dawn.
local function nightness(clock: number): number
	if clock >= 19 or clock < 5.3 then
		return 1
	elseif clock >= 18 then
		return clock - 18
	elseif clock < 6.3 then
		return 1 - (clock - 5.3)
	end
	return 0
end

local night = false
local lastBlend = -1

RunService.RenderStepped:Connect(function()
	if filming() then
		return
	end
	local clock = dayClock()
	if not clock then
		return
	end
	Lighting.ClockTime = clock
	night = isNight(clock)
	local n = math.floor(nightness(clock) * 50 + 0.5) / 50
	if n ~= lastBlend then
		lastBlend = n
		Lighting.Ambient = DAY_AMBIENT:Lerp(NIGHT_AMBIENT, n)
		Lighting.OutdoorAmbient = DAY_OUTDOOR:Lerp(NIGHT_OUTDOOR, n)
	end
end)

---------------------------------------------------------------------------
-- Ferris wheel bulbs chase at night; stage tiles pulse
---------------------------------------------------------------------------

local CHASE = {
	Color3.fromRGB(255, 210, 70),
	Color3.fromRGB(255, 100, 120),
	Color3.fromRGB(110, 230, 140),
	Color3.fromRGB(90, 170, 255),
	Color3.fromRGB(220, 140, 255),
}

local function cameraNear(pos: Vector3, range: number): boolean
	local cam = workspace.CurrentCamera
	return cam ~= nil and (cam.CFrame.Position - pos).Magnitude < range
end

task.spawn(function()
	local world = workspace:WaitForChild("Brightville", 60)
	local ferris = world and world:FindFirstChild("FerrisWheel", true)
	local wheel = ferris and ferris:FindFirstChild("Wheel")
	if not wheel then
		return
	end
	local bulbs: { { part: BasePart, color: Color3 } } = {}
	for _, d in wheel:GetChildren() do
		if d:IsA("BasePart") and d.Name == "Bulb" then
			table.insert(bulbs, { part = d, color = d.Color })
		end
	end
	local step = 0
	local chasing = false
	while wheel.Parent do
		task.wait(0.3)
		if night and not filming() then
			chasing = true
			step += 1
			for i, b in bulbs do
				b.part.Color = CHASE[(i + step) % #CHASE + 1]
			end
		elseif chasing then
			chasing = false
			for _, b in bulbs do
				b.part.Color = b.color
			end
		end
	end
end)

task.spawn(function()
	local beat = 0
	while true do
		task.wait(0.46)
		beat += 1
		local tiles = CollectionService:GetTagged("StageTile")
		if #tiles == 0 or filming() then
			continue
		end
		local first = tiles[1] :: BasePart
		if not cameraNear(first.Position, 220) then
			continue
		end
		for _, tile in tiles do
			if tile:IsA("BasePart") then
				local index = tile:GetAttribute("TileIndex")
				local k = (if type(index) == "number" then index else 1) + beat
				-- Every few beats the whole floor flashes the same colour.
				if beat % 8 == 0 then
					k = beat
				end
				tile.Color = CHASE[k % #CHASE + 1]
				tile.Material = if night then Enum.Material.Neon else Enum.Material.SmoothPlastic
			end
		end
		for _, ring in CollectionService:GetTagged("StagePulse") do
			if ring:IsA("BasePart") then
				ring.Color = CHASE[(beat + (if ring.Size.Y > 1.6 then 0 else 2)) % #CHASE + 1]
			end
		end
	end
end)

---------------------------------------------------------------------------
-- Trampolines and the slide (your own character only)
---------------------------------------------------------------------------

local rayParams = RaycastParams.new()
rayParams.FilterType = Enum.RaycastFilterType.Exclude
local lastBounce = 0
local wasSliding = false

local function popSoundId(): string?
	local life = workspace:FindFirstChild("BrightvilleLife")
	local id = life and life:GetAttribute("Audio_pop")
	return if type(id) == "number" then "rbxassetid://" .. tostring(id) else nil
end

local function boing(at: BasePart)
	local id = popSoundId()
	if not id then
		return
	end
	local s = Instance.new("Sound")
	s.SoundId = id
	s.Volume = 0.35
	s.PlaybackSpeed = 0.7 + math.random() * 0.2
	s.Parent = at
	s:Play()
	task.delay(2, function()
		s:Destroy()
	end)
end

RunService.Heartbeat:Connect(function()
	local character = player.Character
	local hrp = character and character:FindFirstChild("HumanoidRootPart")
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not (hrp and hrp:IsA("BasePart") and humanoid and humanoid.Health > 0) then
		return
	end
	rayParams.FilterDescendantsInstances = { character }
	local reach = math.max(humanoid.HipHeight, 2) + hrp.Size.Y / 2 + 1
	local hit = workspace:Raycast(hrp.Position, V(0, -reach, 0), rayParams)
	local inst = hit and hit.Instance
	local sliding = false
	if inst and CollectionService:HasTag(inst, "Trampoline") then
		local now = os.clock()
		local v = hrp.AssemblyLinearVelocity
		if v.Y < 4 and now - lastBounce > 0.3 then
			lastBounce = now
			local bounce = inst:GetAttribute("Bounce")
			humanoid:ChangeState(Enum.HumanoidStateType.Jumping)
			hrp.AssemblyLinearVelocity = V(v.X, if type(bounce) == "number" then bounce else 70, v.Z)
			boing(hrp)
		end
	elseif inst and CollectionService:HasTag(inst, "Slide") then
		local dir = inst:GetAttribute("SlideDir")
		local speed = inst:GetAttribute("SlideSpeed")
		if typeof(dir) == "Vector3" then
			sliding = true
			hrp.AssemblyLinearVelocity = dir * (if type(speed) == "number" then speed else 50)
		end
	end
	if sliding ~= wasSliding then
		wasSliding = sliding
		if not sliding then
			-- Off the bottom: keep a little run-out speed, flat.
			local v = hrp.AssemblyLinearVelocity
			hrp.AssemblyLinearVelocity = V(v.X * 0.5, math.min(v.Y, 0), v.Z * 0.5)
		end
	end
end)

---------------------------------------------------------------------------
-- UI helpers
---------------------------------------------------------------------------

local GOLD = Color3.fromRGB(255, 196, 46)
local ROYAL = Color3.fromRGB(45, 110, 220)
local PINK = Color3.fromRGB(240, 100, 160)
local GREEN = Color3.fromRGB(70, 180, 100)
local DARK = Color3.fromRGB(40, 42, 54)

local gui = Instance.new("ScreenGui")
gui.Name = "CityHUD"
gui.ResetOnSpawn = false
gui.DisplayOrder = 3
gui.Parent = player:WaitForChild("PlayerGui")

local function corner(parent: Instance, r: number)
	local c = Instance.new("UICorner")
	c.CornerRadius = UDim.new(0, r)
	c.Parent = parent
end

local function button(parent: Instance, text: string, color: Color3, size: UDim2): TextButton
	local b = Instance.new("TextButton")
	b.Size = size
	b.BackgroundColor3 = color
	b.AutoButtonColor = true
	b.Font = Enum.Font.FredokaOne
	b.TextScaled = true
	b.TextColor3 = Color3.new(1, 1, 1)
	b.Text = text
	corner(b, 10)
	local stroke = Instance.new("UIStroke")
	stroke.Thickness = 2
	stroke.Color = DARK
	stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
	stroke.Parent = b
	local pad = Instance.new("UIPadding")
	pad.PaddingTop = UDim.new(0, 6)
	pad.PaddingBottom = UDim.new(0, 6)
	pad.PaddingLeft = UDim.new(0, 6)
	pad.PaddingRight = UDim.new(0, 6)
	pad.Parent = b
	b.Parent = parent
	return b
end

-- Small note at the top of the screen (friend joined, invite not available).
local note = Instance.new("TextLabel")
note.AnchorPoint = Vector2.new(0.5, 0)
note.Position = UDim2.new(0.5, 0, 0, -60)
note.Size = UDim2.fromOffset(420, 44)
note.BackgroundColor3 = ROYAL
note.TextColor3 = Color3.new(1, 1, 1)
note.Font = Enum.Font.FredokaOne
note.TextScaled = true
note.Visible = false
corner(note, 12)
note.Parent = gui
local noteN = 0

local function showNote(text: string)
	noteN += 1
	local my = noteN
	note.Text = text
	note.Visible = true
	note.Position = UDim2.new(0.5, 0, 0, -60)
	TweenService:Create(note, TweenInfo.new(0.35, Enum.EasingStyle.Back), { Position = UDim2.new(0.5, 0, 0, 84) })
		:Play()
	task.delay(4, function()
		if noteN == my then
			local out = TweenService:Create(note, TweenInfo.new(0.3), { Position = UDim2.new(0.5, 0, 0, -60) })
			out:Play()
			out.Completed:Wait()
			if noteN == my then
				note.Visible = false
			end
		end
	end)
end

---------------------------------------------------------------------------
-- Buttons: DANCE / MUSIC / INVITE (top right, under Roblox's top bar)
---------------------------------------------------------------------------

local bar = Instance.new("Frame")
bar.Name = "CityButtons"
bar.AnchorPoint = Vector2.new(1, 0)
bar.Position = UDim2.new(1, -14, 0, 10)
bar.Size = UDim2.fromOffset(348, 42)
bar.BackgroundTransparency = 1
bar.Parent = gui
local list = Instance.new("UIListLayout")
list.FillDirection = Enum.FillDirection.Horizontal
list.HorizontalAlignment = Enum.HorizontalAlignment.Right
list.Padding = UDim.new(0, 8)
list.SortOrder = Enum.SortOrder.LayoutOrder
list.Parent = bar

local danceButton = button(bar, "DANCE", PINK, UDim2.fromOffset(104, 42))
danceButton.LayoutOrder = 1
local musicButton = button(bar, "MUSIC: ON", ROYAL, UDim2.fromOffset(126, 42))
musicButton.LayoutOrder = 2
local inviteButton = button(bar, "INVITE", GREEN, UDim2.fromOffset(100, 42))
inviteButton.LayoutOrder = 3

-- Dance panel: Roblox's default emotes, played on your own avatar.
local panel = Instance.new("Frame")
panel.Name = "DancePanel"
panel.AnchorPoint = Vector2.new(1, 0)
panel.Position = UDim2.new(1, -14, 0, 60)
panel.Size = UDim2.fromOffset(276, 242)
panel.BackgroundColor3 = Color3.fromRGB(255, 248, 232)
panel.Visible = false
corner(panel, 14)
panel.Parent = gui
local grid = Instance.new("UIGridLayout")
grid.CellSize = UDim2.fromOffset(124, 40)
grid.CellPadding = UDim2.fromOffset(8, 8)
grid.SortOrder = Enum.SortOrder.LayoutOrder
grid.Parent = panel
local panelPad = Instance.new("UIPadding")
panelPad.PaddingTop = UDim.new(0, 10)
panelPad.PaddingLeft = UDim.new(0, 10)
panelPad.Parent = panel

-- Roblox's own default animations (the ones the default Animate script uses).
local EMOTE_IDS = {
	R15 = {
		dance = 507771019,
		dance2 = 507776043,
		dance3 = 507777268,
		wave = 507770239,
		cheer = 507770677,
		laugh = 507770818,
		point = 507770453,
	},
	R6 = {
		dance = 182435998,
		dance2 = 182436842,
		dance3 = 182436935,
		wave = 128777973,
		cheer = 129423030,
		laugh = 129423131,
		point = 128853357,
	},
}
local LOOPED = { dance = true, dance2 = true, dance3 = true }

local ownTrack: AnimationTrack? = nil

local function stopOwnTrack()
	if ownTrack then
		ownTrack:Stop(0.2)
		ownTrack = nil
	end
end

local function playEmote(name: string)
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not (character and humanoid) then
		return
	end
	stopOwnTrack()
	-- 1) The default Animate script's own emote hook (works when standing still).
	local animate = character:FindFirstChild("Animate")
	local hook = animate and animate:FindFirstChild("PlayEmote")
	if hook and hook:IsA("BindableFunction") then
		local ok, played = pcall(function()
			return hook:Invoke(name)
		end)
		if ok and played then
			return
		end
	end
	-- 2) Fallback: play the same default animation ourselves.
	local rig = if humanoid.RigType == Enum.HumanoidRigType.R15 then "R15" else "R6"
	local id = EMOTE_IDS[rig][name]
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not (id and animator) then
		return
	end
	local anim = Instance.new("Animation")
	anim.AnimationId = "rbxassetid://" .. tostring(id)
	local ok, track = pcall(function()
		return animator:LoadAnimation(anim)
	end)
	if ok and track then
		track.Priority = Enum.AnimationPriority.Action
		track.Looped = LOOPED[name] == true
		track:Play(0.2)
		ownTrack = track
	end
end

-- Our own fallback track stops as soon as you move or jump.
RunService.Heartbeat:Connect(function()
	if not ownTrack then
		return
	end
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	if not humanoid or humanoid.MoveDirection.Magnitude > 0.1 or humanoid.Jump then
		stopOwnTrack()
	end
end)

local EMOTES = {
	{ "DANCE 1", "dance" },
	{ "DANCE 2", "dance2" },
	{ "DANCE 3", "dance3" },
	{ "WAVE", "wave" },
	{ "CHEER", "cheer" },
	{ "LAUGH", "laugh" },
	{ "POINT", "point" },
}
for i, e in EMOTES do
	local b = button(panel, e[1], if i <= 3 then PINK else ROYAL, UDim2.fromOffset(124, 40))
	b.LayoutOrder = i
	b.Activated:Connect(function()
		playEmote(e[2])
	end)
end
local wheelButton = button(panel, "MY EMOTES", GOLD, UDim2.fromOffset(124, 40))
wheelButton.LayoutOrder = #EMOTES + 1
wheelButton.Activated:Connect(function()
	-- Roblox's built-in emote wheel (shows the emotes on your own avatar).
	local ok = pcall(function()
		GuiService:SetEmotesMenuOpen(true)
	end)
	if not ok then
		showNote("The emote wheel isn't available here.")
	end
	panel.Visible = false
end)

danceButton.Activated:Connect(function()
	panel.Visible = not panel.Visible
end)

-- Music on/off: mutes the plaza / stage music for you only.
local muted = false
local baseVolume: { [Sound]: number } = {}

local function musicSounds(): { Sound }
	local out = {}
	local life = workspace:FindFirstChild("BrightvilleLife")
	local audio = life and life:FindFirstChild("Audio")
	if audio then
		for _, d in audio:GetDescendants() do
			if d:IsA("Sound") and d.Name == "PlazaMusic" then
				table.insert(out, d)
			end
		end
	end
	for _, s in CollectionService:GetTagged("CityMusic") do
		if s:IsA("Sound") then
			table.insert(out, s)
		end
	end
	return out
end

local function applyMusic()
	for _, s in musicSounds() do
		if baseVolume[s] == nil then
			baseVolume[s] = s.Volume
		end
		s.Volume = if muted then 0 else baseVolume[s]
	end
end

musicButton.Activated:Connect(function()
	muted = not muted
	musicButton.Text = if muted then "MUSIC: OFF" else "MUSIC: ON"
	musicButton.BackgroundColor3 = if muted then Color3.fromRGB(120, 120, 130) else ROYAL
	applyMusic()
end)
task.spawn(function()
	while true do
		task.wait(2)
		if muted then
			applyMusic() -- the music can come back (e.g. after filming)
		end
	end
end)

-- Invite: Roblox's own invite screen (Roblox applies its own age/parental rules).
inviteButton.Activated:Connect(function()
	local ok, can = pcall(function()
		return SocialService:CanSendGameInviteAsync(player)
	end)
	if ok and can then
		pcall(function()
			SocialService:PromptGameInvite(player)
		end)
	else
		showNote("Invites aren't available right now.")
	end
end)

-- A friendly note when one of your Roblox friends joins this server.
Players.PlayerAdded:Connect(function(other: Player)
	if other == player then
		return
	end
	task.spawn(function()
		local ok, isFriend = pcall(function()
			return player:IsFriendsWith(other.UserId)
		end)
		if ok and isFriend then
			showNote(other.DisplayName .. " (your friend) is here!")
		end
	end)
end)

---------------------------------------------------------------------------
-- Quick-start arrow to the first Cheer Star (once per visit)
---------------------------------------------------------------------------

task.spawn(function()
	local target = QuestSpots.stars[1]
	if not target then
		return
	end
	local arrow = Instance.new("Model")
	arrow.Name = "QuickStartArrow"
	local function piece(size: Vector3): BasePart
		local p = Instance.new("Part")
		p.Size = size
		p.Color = GOLD
		p.Material = Enum.Material.Neon
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Parent = arrow
		return p
	end
	local shaft = piece(V(0.45, 0.45, 2.6))
	local armL = piece(V(0.45, 0.45, 1.8))
	local armR = piece(V(0.45, 0.45, 1.8))
	local tag = Instance.new("BillboardGui")
	tag.Size = UDim2.fromOffset(220, 36)
	tag.StudsOffset = V(0, 1.6, 0)
	tag.AlwaysOnTop = true
	tag.LightInfluence = 0
	tag.Parent = shaft
	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = GOLD
	label.TextStrokeTransparency = 0.3
	label.Text = "FIRST CHEER STAR!"
	label.Parent = tag

	local done = false
	task.spawn(function()
		local remotes = ReplicatedStorage:WaitForChild("Remotes", 30)
		local folder = remotes and remotes:WaitForChild("GlowQuests", 30)
		local event = folder and folder:WaitForChild("GlowEvent", 30)
		if event and event:IsA("RemoteEvent") then
			local conn
			conn = event.OnClientEvent:Connect(function(name)
				if name == "star" then
					done = true
					conn:Disconnect()
				end
			end)
		end
	end)

	local started = os.clock()
	arrow.Parent = workspace
	local conn
	conn = RunService.RenderStepped:Connect(function()
		local character = player.Character
		local hrp = character and character:FindFirstChild("HumanoidRootPart")
		local flat = hrp and V(target.X - hrp.Position.X, 0, target.Z - hrp.Position.Z)
		if done or os.clock() - started > 150 or (flat and flat.Magnitude < 8) then
			conn:Disconnect()
			arrow:Destroy()
			return
		end
		if not (hrp and flat) or filming() then
			arrow.Parent = nil
			return
		end
		arrow.Parent = workspace
		local dir = flat.Unit
		local bob = math.sin(os.clock() * 4) * 0.25
		local pos = hrp.Position + dir * 4.5 + V(0, 0.6 + bob, 0)
		local cf = CFrame.lookAt(pos, pos + dir)
		shaft.CFrame = cf * CFrame.new(0, 0, 0.4)
		armL.CFrame = cf * CFrame.new(0, 0, -0.9) * CFrame.Angles(0, math.rad(-38), 0) * CFrame.new(0, 0, 0.85)
		armR.CFrame = cf * CFrame.new(0, 0, -0.9) * CFrame.Angles(0, math.rad(38), 0) * CFrame.new(0, 0, 0.85)
	end)
end)
