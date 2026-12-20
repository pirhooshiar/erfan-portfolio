--[[
	CameraRig (film-set helper, Studio only)
	----------------------------------------
	Named, repeatable camera moves for recording smooth in-engine shots of
	Brightville. Nothing in the game requires this module, and every function
	does nothing outside Roblox Studio, so players never see it.

	HOW TO USE (Studio):
	  1. Press Play (F5).
	  2. In the Test tab, make sure you are looking at the CLIENT view
	     (the command bar runs in whichever view is current).
	  3. In the command bar (View > Command Bar), run for example:

	       local Rig = require(game.ReplicatedStorage.FilmSet.CameraRig)
	       Rig.list()                    -- print every shot
	       Rig.play("PlazaWide")         -- run one shot (HUD hidden)
	       Rig.play("TwoShot", { duration = 10 })
	       Rig.sequence({ "PlazaWide", "TwoShot", "OverShoulder" })
	       Rig.hold("GymWide")           -- freeze on a shot's first frame
	       Rig.stop()                    -- give the camera back

	  4. Start your screen recorder, then run the shot.

	Shot kinds:
	  * "move"   - glide from one camera position/target to another
	  * "orbit"  - circle around a point
	  * "follow" - stay locked relative to the local player's character
	Shots can also be functions that build one of the above at play time
	(used for anything that depends on where the player or their pet is).

	Film scenes (FilmDirector, keys 1-9 / 0 / Shift+1-9) use two more helpers:
	  CameraRig.sampleKeys(keys, t, resolve)  -- keyframed path, see below
	  CameraRig.evaluate(name, alpha)         -- a preset's frame at 0..1
	and set CameraRig.liveAllowed = true once the server has confirmed the
	owner, so these presets also work for the owner in the live game.

	Options for play():
	  duration   - override the shot length in seconds
	  fov        - override the field of view
	  easing     - an Enum.EasingStyle (default Sine)
	  loop       - true to repeat until stop()
	  keepHud    - true to leave the HUD and prompts visible
	  hideSelf   - true to make your own character invisible for the shot
]]

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local TweenService = game:GetService("TweenService")

local Layout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Layout"))

local CameraRig = {}

type MoveShot = {
	kind: "move",
	from: { pos: Vector3, look: Vector3 },
	to: { pos: Vector3, look: Vector3 },
	duration: number,
	fov: number?,
	note: string?,
}
type OrbitShot = {
	kind: "orbit",
	center: Vector3,
	radius: number,
	height: number,
	startDeg: number,
	endDeg: number,
	lookOffset: Vector3?,
	duration: number,
	fov: number?,
	note: string?,
}
type FollowShot = {
	kind: "follow",
	offset: Vector3, -- camera position relative to the character's root
	lookOffset: Vector3, -- point to look at, relative to the root
	duration: number,
	fov: number?,
	note: string?,
}
type Shot = MoveShot | OrbitShot | FollowShot

export type PlayOptions = {
	duration: number?,
	fov: number?,
	easing: Enum.EasingStyle?,
	loop: boolean?,
	keepHud: boolean?,
	hideSelf: boolean?,
}

local UP = Vector3.new(0, 1, 0)
local EYE = 4.5 -- eye height of a standing R6 character above the floor

-- Head-height world position of an NPC (from Layout, so it works before NPCs load).
local function npcHead(id: string, scale: number?): Vector3
	local p = Layout.NPC[id].pos
	return Vector3.new(p.X, Layout.FLOOR_Y + EYE * (scale or 1), p.Z)
end

-- Camera just behind and to the right of `from`'s shoulder, looking at `to`.
local function overShoulder(fromId: string, toId: string): MoveShot
	local a = npcHead(fromId)
	local b = npcHead(toId)
	local dir = (b - a).Unit
	local right = dir:Cross(UP).Unit
	local start = a - dir * 3.4 + right * 1.6 + UP * 0.3
	return {
		kind = "move",
		from = { pos = start, look = b },
		to = { pos = start + dir * 1.2 + right * 0.2, look = b },
		duration = 6,
		fov = 42,
		note = "Over " .. fromId .. "'s shoulder onto " .. toId,
	}
end

local gym = Layout.Gym.center
local ferris = Layout.Ferris.center
local screen = Layout.Screen.position
local maxHead = npcHead("MaxShine")
local gloomHead = npcHead("Gloom")
local twoShotMid = (maxHead + gloomHead) / 2
local kaiHead = npcHead("Kai", 0.85)
local blokkoHead = npcHead("Blokko")
local rope = Layout.Gym.rope

-- Every preset shot. Add your own here; names are what you pass to play().
CameraRig.shots = {
	-- Wide establishing shots ------------------------------------------------
	PlazaWide = {
		kind = "move",
		from = { pos = Vector3.new(0, 16, 78), look = Vector3.new(0, 12, -40) },
		to = { pos = Vector3.new(0, 11, 50), look = Vector3.new(0, 10, -40) },
		duration = 8,
		fov = 60,
		note = "Slow push-in across the plaza toward the stadium and giant screen",
	},
	PlazaCrane = {
		kind = "move",
		from = { pos = Vector3.new(26, 4, 40), look = Vector3.new(0, 6, -30) },
		to = { pos = Vector3.new(26, 34, 56), look = Vector3.new(0, 12, -40) },
		duration = 8,
		fov = 60,
		note = "Crane up from ground level to reveal the whole plaza",
	},
	StadiumPan = {
		kind = "orbit",
		center = Layout.Stadium.center,
		radius = 40, -- passes behind Max Shine and Gloom, in front of the stands
		height = 8,
		startDeg = 150,
		endDeg = 210,
		lookOffset = Vector3.new(0, 12, -60),
		duration = 9,
		fov = 55,
		note = "Slow arc in front of the stands, looking up at the crowd",
	},
	ScreenPushIn = {
		kind = "move",
		from = { pos = Vector3.new(0, 20, -20), look = screen },
		to = { pos = Vector3.new(0, 30, -55), look = screen },
		duration = 6,
		fov = 50,
		note = "Push in on the giant screen",
	},
	FerrisReveal = {
		kind = "move",
		from = { pos = Vector3.new(-60, 4, 12), look = Vector3.new(ferris.X, 6, ferris.Z) },
		to = { pos = Vector3.new(-62, 6, 14), look = ferris + Vector3.new(0, 18, 0) },
		duration = 6,
		fov = 55,
		note = "Tilt up the Ferris wheel from its base",
	},
	GymWide = {
		kind = "move",
		from = { pos = Vector3.new(gym.X - 37, 18, 24), look = Vector3.new(gym.X + 10, 6, -10) },
		to = { pos = Vector3.new(gym.X - 25, 16, 24), look = Vector3.new(gym.X + 20, 6, -10) },
		duration = 8,
		fov = 62,
		note = "Wide dolly across the gym: bleachers, scoreboard and rope",
	},
	GymBleachers = {
		kind = "move",
		from = { pos = Vector3.new(gym.X - 28, 6, 4), look = Vector3.new(gym.X - 28, 6, -24) },
		to = { pos = Vector3.new(gym.X + 28, 6, 4), look = Vector3.new(gym.X + 28, 6, -24) },
		duration = 10,
		fov = 50,
		note = "Side-on tracking shot along the bleachers",
	},
	ScoreboardLookUp = {
		kind = "move",
		from = { pos = Vector3.new(gym.X, 3, -2), look = Layout.Gym.scoreboard },
		to = { pos = Vector3.new(gym.X + 2, 2.5, 0), look = Layout.Gym.scoreboard + Vector3.new(0, 1, 0) },
		duration = 5,
		fov = 45,
		note = "Low angle looking up at the hanging scoreboard",
	},
	RopeTiltUp = {
		kind = "move",
		from = { pos = Vector3.new(rope.X - 10, 4, rope.Z + 8), look = Vector3.new(rope.X, 3, rope.Z) },
		to = { pos = Vector3.new(rope.X - 10, 6, rope.Z + 8), look = Vector3.new(rope.X, 26, rope.Z) },
		duration = 5,
		fov = 50,
		note = "Tilt up the climbing rope to the ceiling",
	},

	-- Character shots ----------------------------------------------------
	TwoShot = {
		kind = "move",
		from = { pos = twoShotMid + Vector3.new(-6, -0.5, 15), look = twoShotMid + Vector3.new(0, -0.6, 0) },
		to = { pos = twoShotMid + Vector3.new(6, -0.5, 15), look = twoShotMid + Vector3.new(0, -0.6, 0) },
		duration = 7,
		fov = 40,
		note = "Max Shine and Gloom together, slow slide left to right",
	},
	OverShoulder = overShoulder("Gloom", "MaxShine"),
	OverShoulderReverse = overShoulder("MaxShine", "Gloom"),
	KaiHero = {
		kind = "move",
		from = { pos = kaiHead + Vector3.new(-11, -3, -2), look = kaiHead + Vector3.new(0, 0.5, 0) },
		to = { pos = kaiHead + Vector3.new(-7, -3.2, -1.2), look = kaiHead + Vector3.new(0, 0.8, 0) },
		duration = 5,
		fov = 45,
		note = "Low-angle push-in on Kai and his foam finger",
	},
	BlokkoHello = {
		kind = "orbit",
		center = blokkoHead,
		radius = 8,
		height = -0.5,
		startDeg = 20,
		endDeg = 60,
		lookOffset = Vector3.new(0, -0.5, 0),
		duration = 6,
		fov = 45,
		note = "Gentle arc around Blokko by the spawn",
	},

	-- Shots built at play time (need the local player) --------------------
	PlayerOTS = function(): Shot?
		return {
			kind = "follow",
			offset = Vector3.new(1.8, 2.2, 6),
			lookOffset = Vector3.new(0.4, 1.5, -12),
			duration = 12,
			fov = 55,
			note = "Over your own shoulder, following you as you walk",
		}
	end,
	PlayerFront = function(): Shot?
		return {
			kind = "follow",
			offset = Vector3.new(0, 1.6, -9),
			lookOffset = Vector3.new(0, 1.2, 0),
			duration = 12,
			fov = 45,
			note = "Walking toward camera (camera stays in front of you)",
		}
	end,
	PetOrbit = function(): Shot?
		local player = Players.LocalPlayer
		local pets = workspace:FindFirstChild("ActivePets")
		local pet = player and pets and pets:FindFirstChild(tostring(player.UserId))
		if not (pet and pet:IsA("Model")) then
			warn("[CameraRig] PetOrbit: equip a pet first.")
			return nil
		end
		return {
			kind = "orbit",
			center = pet:GetPivot().Position,
			radius = 5,
			height = 0.6,
			startDeg = -30,
			endDeg = 60,
			duration = 6,
			fov = 40,
			note = "Orbit around your pet",
		}
	end,
} :: { [string]: Shot | () -> Shot? }

---------------------------------------------------------------------------
-- Internals
---------------------------------------------------------------------------

local active: RBXScriptConnection? = nil
local saved: { cameraType: Enum.CameraType, fov: number }? = nil
local hiddenGuis: { ScreenGui } = {}
local hiddenParts: { BasePart } = {}
local promptsWereEnabled = true
local finishedSignal = Instance.new("BindableEvent")

-- Set by the FilmDirector after the server confirms the owner (live game).
CameraRig.liveAllowed = false

local function isAllowed(): boolean
	if not RunService:IsStudio() and not CameraRig.liveAllowed then
		warn("[CameraRig] Studio only.")
		return false
	end
	return true
end

local function resolve(name: string): Shot?
	local entry = CameraRig.shots[name]
	if entry == nil then
		warn("[CameraRig] No shot called '" .. tostring(name) .. "'. Run CameraRig.list() to see them.")
		return nil
	end
	if type(entry) == "function" then
		return entry()
	end
	return entry :: Shot
end

local function localRoot(): BasePart?
	local player = Players.LocalPlayer
	local character = player and player.Character
	return character and character:FindFirstChild("HumanoidRootPart") :: BasePart?
end

-- The camera CFrame for a shot at progress alpha (0..1, already eased).
local function frameAt(shot: Shot, alpha: number): CFrame?
	if shot.kind == "move" then
		local s = shot :: MoveShot
		local pos = s.from.pos:Lerp(s.to.pos, alpha)
		local look = s.from.look:Lerp(s.to.look, alpha)
		return CFrame.lookAt(pos, look)
	elseif shot.kind == "orbit" then
		local s = shot :: OrbitShot
		local deg = s.startDeg + (s.endDeg - s.startDeg) * alpha
		local rad = math.rad(deg)
		-- 0 degrees = camera on the +Z side (south) of the centre.
		local pos = s.center + Vector3.new(math.sin(rad) * s.radius, s.height, math.cos(rad) * s.radius)
		return CFrame.lookAt(pos, s.center + (s.lookOffset or Vector3.zero))
	elseif shot.kind == "follow" then
		local s = shot :: FollowShot
		local root = localRoot()
		if not root then
			return nil
		end
		-- Use only the character's yaw so the camera doesn't bounce with the walk cycle.
		local look = root.CFrame.LookVector
		local flat = Vector3.new(look.X, 0, look.Z)
		if flat.Magnitude < 1e-3 then
			flat = Vector3.new(0, 0, -1)
		end
		local basis = CFrame.lookAt(root.Position, root.Position + flat.Unit)
		return CFrame.lookAt(basis:PointToWorldSpace(s.offset), basis:PointToWorldSpace(s.lookOffset))
	end
	return nil
end

local function setCleanFrame(clean: boolean, hideSelf: boolean?)
	local player = Players.LocalPlayer
	if clean then
		if player then
			local playerGui = player:FindFirstChildOfClass("PlayerGui")
			if playerGui then
				for _, child in playerGui:GetChildren() do
					if child:IsA("ScreenGui") and child.Enabled then
						child.Enabled = false
						table.insert(hiddenGuis, child)
					end
				end
			end
		end
		pcall(function()
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
		end)
		pcall(function()
			promptsWereEnabled = ProximityPromptService.Enabled
			ProximityPromptService.Enabled = false
		end)
		if hideSelf and player and player.Character then
			for _, part in player.Character:GetDescendants() do
				if part:IsA("BasePart") then
					part.LocalTransparencyModifier = 1
					table.insert(hiddenParts, part)
				end
			end
		end
	else
		for _, screenGui in hiddenGuis do
			screenGui.Enabled = true
		end
		table.clear(hiddenGuis)
		for _, part in hiddenParts do
			part.LocalTransparencyModifier = 0
		end
		table.clear(hiddenParts)
		pcall(function()
			StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, true)
		end)
		pcall(function()
			ProximityPromptService.Enabled = promptsWereEnabled
		end)
	end
end

local function disconnect()
	if active then
		active:Disconnect()
		active = nil
	end
end

-- Connects to the per-frame signal (RenderStepped while playing, Heartbeat otherwise).
local function everyFrame(callback: (number) -> ()): RBXScriptConnection
	if RunService:IsRunning() and RunService:IsClient() then
		return RunService.RenderStepped:Connect(callback)
	end
	return RunService.Heartbeat:Connect(callback)
end

---------------------------------------------------------------------------
-- Film-scene helpers (keyframed paths)
---------------------------------------------------------------------------

-- One camera keyframe. `pos` / `look` are Vector3s, or anything `resolve`
-- turns into a Vector3 (the scene player uses actor-relative points).
-- `ease` shapes the move INTO this key: "inout" (default), "in", "out", "linear".
export type CameraKey = { t: number, pos: any, look: any, fov: number?, ease: string? }

local EASES = {
	inout = { Enum.EasingStyle.Sine, Enum.EasingDirection.InOut },
	["in"] = { Enum.EasingStyle.Sine, Enum.EasingDirection.In },
	out = { Enum.EasingStyle.Sine, Enum.EasingDirection.Out },
	quadout = { Enum.EasingStyle.Quad, Enum.EasingDirection.Out },
}

-- Samples a keyframed path at time t (seconds). Returns the camera CFrame and
-- the FOV (nil if no key sets one).
function CameraRig.sampleKeys(keys: { CameraKey }, t: number, resolve: ((any) -> Vector3)?): (CFrame, number?)
	local function point(p: any): Vector3
		if typeof(p) == "Vector3" then
			return p
		end
		return if resolve then resolve(p) else Vector3.zero
	end
	local a, b = keys[1], keys[1]
	for i = 1, #keys - 1 do
		if t >= keys[i].t then
			a, b = keys[i], keys[i + 1]
		end
	end
	local alpha = 0
	if b ~= a and b.t > a.t then
		alpha = math.clamp((t - a.t) / (b.t - a.t), 0, 1)
		if b.ease ~= "linear" then
			local e = EASES[b.ease or "inout"] or EASES.inout
			alpha = TweenService:GetValue(alpha, e[1], e[2])
		end
	end
	local pos = point(a.pos):Lerp(point(b.pos), alpha)
	local look = point(a.look):Lerp(point(b.look), alpha)
	local fov: number? = nil
	if a.fov and b.fov then
		fov = a.fov + (b.fov - a.fov) * alpha
	else
		fov = a.fov or b.fov
	end
	if (look - pos).Magnitude < 1e-3 then
		look = pos + Vector3.new(0, 0, -1)
	end
	return CFrame.lookAt(pos, look), fov
end

-- A preset shot's camera frame at alpha (0..1, eased like play()). Lets film
-- scenes reuse the named presets above.
function CameraRig.evaluate(name: string, alpha: number): (CFrame?, number?)
	local shot = resolve(name)
	if not shot then
		return nil, nil
	end
	local a = if shot.kind == "follow"
		then alpha
		else TweenService:GetValue(math.clamp(alpha, 0, 1), Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	return frameAt(shot, a), shot.fov
end

---------------------------------------------------------------------------
-- Public API
---------------------------------------------------------------------------

-- Prints every shot name with its note.
function CameraRig.list()
	local names = {}
	for name in CameraRig.shots do
		table.insert(names, name)
	end
	table.sort(names)
	print("[CameraRig] Shots:")
	for _, name in names do
		local entry = CameraRig.shots[name]
		local note = if type(entry) == "table" then (entry :: any).note else "(built at play time)"
		print(string.format("  %-20s %s", name, tostring(note or "")))
	end
	return names
end

-- Plays a shot. Returns immediately; use CameraRig.wait() or sequence() to wait.
function CameraRig.play(name: string, options: PlayOptions?)
	if not isAllowed() then
		return
	end
	local shot = resolve(name)
	if not shot then
		return
	end
	local opts = options or {}
	local camera = workspace.CurrentCamera
	disconnect()

	if not saved then
		saved = { cameraType = camera.CameraType, fov = camera.FieldOfView }
		setCleanFrame(not opts.keepHud, opts.hideSelf)
	end
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = opts.fov or shot.fov or 60

	local duration = math.max(opts.duration or shot.duration, 0.1)
	local easing = opts.easing or Enum.EasingStyle.Sine
	local started = os.clock()

	print(string.format("[CameraRig] %s (%.1fs)", name, duration))
	active = everyFrame(function()
		local elapsed = os.clock() - started
		local t = elapsed / duration
		if t >= 1 then
			if opts.loop then
				started = os.clock()
				t = 0
			else
				t = 1
			end
		end
		local alpha = if shot.kind == "follow" then t else TweenService:GetValue(t, easing, Enum.EasingDirection.InOut)
		local cf = frameAt(shot, alpha)
		if cf then
			camera.CFrame = cf
		end
		if t >= 1 and not opts.loop then
			disconnect()
			finishedSignal:Fire(name)
		end
	end)
end

-- Freezes the camera on a shot's first frame (good for lining up a recording).
function CameraRig.hold(name: string, options: PlayOptions?)
	if not isAllowed() then
		return
	end
	local shot = resolve(name)
	if not shot then
		return
	end
	local opts = options or {}
	local camera = workspace.CurrentCamera
	disconnect()
	if not saved then
		saved = { cameraType = camera.CameraType, fov = camera.FieldOfView }
		setCleanFrame(not opts.keepHud, opts.hideSelf)
	end
	camera.CameraType = Enum.CameraType.Scriptable
	camera.FieldOfView = opts.fov or shot.fov or 60
	local cf = frameAt(shot, 0)
	if cf then
		camera.CFrame = cf
	end
end

-- Waits until the current shot finishes (or `timeout` seconds pass).
function CameraRig.wait(timeout: number?)
	if not active then
		return
	end
	local done = false
	local connection = finishedSignal.Event:Connect(function()
		done = true
	end)
	local deadline = os.clock() + (timeout or 60)
	while not done and active and os.clock() < deadline do
		task.wait()
	end
	connection:Disconnect()
end

-- Plays shots back to back, with an optional pause between them, then stops.
function CameraRig.sequence(names: { string }, gapSeconds: number?, options: PlayOptions?)
	if not isAllowed() then
		return
	end
	task.spawn(function()
		for i, name in names do
			CameraRig.play(name, options)
			CameraRig.wait()
			if i < #names and gapSeconds and gapSeconds > 0 then
				task.wait(gapSeconds)
			end
		end
		CameraRig.stop()
	end)
end

-- Stops any shot and hands the camera back to the player.
function CameraRig.stop()
	disconnect()
	local camera = workspace.CurrentCamera
	if saved then
		camera.FieldOfView = saved.fov
		camera.CameraType = if RunService:IsRunning() then Enum.CameraType.Custom else saved.cameraType
		local player = Players.LocalPlayer
		local character = player and player.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			camera.CameraSubject = humanoid
		end
		saved = nil
	end
	setCleanFrame(false)
end

-- Optional: number-key shortcuts while testing in Studio (LeftAlt + 1..9).
-- Run once from the command bar: require(game.ReplicatedStorage.FilmSet.CameraRig).bindKeys()
function CameraRig.bindKeys(names: { string }?)
	if not isAllowed() then
		return
	end
	local UserInputService = game:GetService("UserInputService")
	local order = names
		or {
			"PlazaWide",
			"PlazaCrane",
			"TwoShot",
			"OverShoulder",
			"FerrisReveal",
			"GymWide",
			"GymBleachers",
			"KaiHero",
			"PetOrbit",
		}
	local keys = {
		Enum.KeyCode.One,
		Enum.KeyCode.Two,
		Enum.KeyCode.Three,
		Enum.KeyCode.Four,
		Enum.KeyCode.Five,
		Enum.KeyCode.Six,
		Enum.KeyCode.Seven,
		Enum.KeyCode.Eight,
		Enum.KeyCode.Nine,
	}
	UserInputService.InputBegan:Connect(function(input, processed)
		if processed or not UserInputService:IsKeyDown(Enum.KeyCode.LeftAlt) then
			return
		end
		if input.KeyCode == Enum.KeyCode.Zero then
			CameraRig.stop()
			return
		end
		for i, key in keys do
			if input.KeyCode == key and order[i] then
				CameraRig.play(order[i])
			end
		end
	end)
	print("[CameraRig] LeftAlt + 1..9 play shots, LeftAlt + 0 stops:")
	for i, name in order do
		print(string.format("  Alt+%d  %s", i, name))
	end
end

return CameraRig
