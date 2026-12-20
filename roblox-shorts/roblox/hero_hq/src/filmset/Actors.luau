--[[
	Actors (client)
	---------------
	Scene actors: client-only clones of the templates in
	ReplicatedStorage.FilmActors (made by the server's FilmService).

	Each actor has an anchored HumanoidRootPart that this module moves every
	frame (walks, flights, dives, hanging from a bar), plus three animation
	layers on top:
	  1. a looping base animation (idle / walk / climb), built-in R6 ids;
	  2. one-shot gestures (wave / point / cheer / jump), built-in R6 ids;
	  3. a pose layer: Motor6D C0 offsets eased in by this module, plus small
	     oscillations (wave, shake, kicking legs). The pose layer is also the
	     fallback whenever a built-in animation fails to load.

	Joint frames (worked out from the R6 C0 matrices):
	  RS / RH  (right shoulder / hip): +Z angle swings the limb forward/up,
	           -X angle lifts it out to the side, +Y angle turns a forward limb inward.
	  LS / LH  (left): -Z angle swings forward/up, -X angle lifts it out to the
	           side, -Y angle turns a forward limb inward.
	  N (neck): -X angle looks up, +X looks down, +Z turns the head to its left.
]]

local ContentProvider = game:GetService("ContentProvider")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local FilmConfig = require(script.Parent.FilmConfig)

local Actors = {}

local rad = math.rad
local Angles = CFrame.Angles

---------------------------------------------------------------------------
-- Built-in R6 animations (Roblox-owned, usable in every experience)
---------------------------------------------------------------------------

Actors.ANIMS = {
	idle = "rbxassetid://180435571",
	walk = "rbxassetid://180426354",
	jump = "rbxassetid://125750702",
	fall = "rbxassetid://180436148",
	climb = "rbxassetid://180436334",
	sit = "rbxassetid://178130996",
	wave = "rbxassetid://128777973",
	point = "rbxassetid://128853357",
	cheer = "rbxassetid://129423030",
	laugh = "rbxassetid://129423131",
}

local animStatus: { [string]: boolean } = {} -- name -> loaded OK
local preloaded = false

-- Loads the animation assets once. Anything that fails uses the pose fallback.
function Actors.preload()
	if preloaded then
		return
	end
	preloaded = true
	local list = {}
	local byId: { [string]: string } = {}
	for name, id in Actors.ANIMS do
		local a = Instance.new("Animation")
		a.AnimationId = id
		table.insert(list, a)
		byId[id] = name
		animStatus[name] = false
	end
	local ok = pcall(function()
		ContentProvider:PreloadAsync(list, function(assetId: string, status: Enum.AssetFetchStatus)
			local name = byId[assetId]
			if name then
				animStatus[name] = status == Enum.AssetFetchStatus.Success
			end
		end)
	end)
	if not ok then
		warn("[Film] Animation preload failed; using pose fallbacks.")
	end
	local failed = {}
	for name, good in animStatus do
		if not good then
			table.insert(failed, name)
		end
	end
	if #failed > 0 then
		table.sort(failed)
		warn("[Film] Pose fallback for: " .. table.concat(failed, ", "))
	end
end

---------------------------------------------------------------------------
-- Poses (Motor6D C0 offsets)
---------------------------------------------------------------------------

local JOINT_NAMES = {
	RS = "Right Shoulder",
	LS = "Left Shoulder",
	RH = "Right Hip",
	LH = "Left Hip",
	N = "Neck",
}

Actors.POSES = {
	rest = {},
	fingerUp = { RS = Angles(0, 0, rad(170)) },
	fingerToCamera = { RS = Angles(0, rad(10), rad(125)) },
	armUpL = { LS = Angles(0, 0, rad(-172)) },
	point = { RS = Angles(0, 0, rad(90)) },
	pointDown = { RS = Angles(0, 0, rad(48)), N = Angles(rad(18), 0, 0) },
	pointRight = { RS = Angles(rad(-88), 0, 0) },
	cheer = { RS = Angles(rad(-150), 0, 0), LS = Angles(rad(-150), 0, 0) },
	armsOut = { RS = Angles(rad(-82), 0, 0), LS = Angles(rad(-82), 0, 0), N = Angles(rad(-12), 0, 0) },
	cupHands = { RS = Angles(0, rad(32), rad(128)), LS = Angles(0, rad(-32), rad(-128)) },
	crossArms = { RS = Angles(0, rad(42), rad(84)), LS = Angles(0, rad(-42), rad(-84)) },
	glove = { RS = Angles(0, rad(38), rad(104)), N = Angles(rad(16), 0, rad(-8)) },
	hangL = { LS = Angles(0, 0, rad(-176)), N = Angles(rad(-25), 0, 0) },
	climb = { RS = Angles(0, 0, rad(160)), LS = Angles(0, 0, rad(-140)) },
	hover = { RH = Angles(0, 0, rad(-12)), LH = Angles(0, 0, rad(12)) },
	fly = { RS = Angles(0, 0, rad(176)), LS = Angles(0, 0, rad(-18)), RH = Angles(0, 0, rad(-8)) },
	sit = { RH = Angles(0, 0, rad(90)), LH = Angles(0, 0, rad(-90)) },
	holdCard = { RS = Angles(0, rad(22), rad(140)), LS = Angles(0, rad(-22), rad(-140)), N = Angles(rad(-15), 0, 0) },
	reachUp = { RS = Angles(0, 0, rad(165)), LS = Angles(0, 0, rad(-165)), N = Angles(rad(-35), 0, 0) },
	holdOut = { RS = Angles(0, rad(8), rad(80)) },
	takeFinger = { RS = Angles(0, rad(-5), rad(70)) },
	grabWrist = { RS = Angles(0, rad(-10), rad(150)), LS = Angles(0, 0, rad(-60)) },
	carry = { RS = Angles(0, rad(45), rad(55)), LS = Angles(0, 0, rad(-120)) },
	phoneUp = { RS = Angles(0, rad(18), rad(118)) },
	stopHand = { RS = Angles(0, 0, rad(100)) },
	lookUp = { N = Angles(rad(-35), 0, 0) },
	headDown = { N = Angles(rad(22), 0, 0) },
	waveFallback = { RS = Angles(rad(-150), 0, 0) },
}

---------------------------------------------------------------------------
-- Faces (drawn on a thin plate in front of the head; "smile" = classic decal)
---------------------------------------------------------------------------

local INK = Color3.fromRGB(30, 26, 30)

local function dot(parent: Instance, x: number, y: number, w: number, h: number, color: Color3?, rot: number?)
	local f = Instance.new("Frame")
	f.AnchorPoint = Vector2.new(0.5, 0.5)
	f.Position = UDim2.fromScale(x, y)
	f.Size = UDim2.fromScale(w, h)
	f.BackgroundColor3 = color or INK
	f.BorderSizePixel = 0
	f.Rotation = rot or 0
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.5, 0)
	corner.Parent = f
	f.Parent = parent
	return f
end

local FACES: { [string]: (Frame) -> () } = {
	shout = function(g)
		dot(g, 0.36, 0.32, 0.08, 0.2)
		dot(g, 0.64, 0.32, 0.08, 0.2)
		dot(g, 0.5, 0.7, 0.24, 0.34, Color3.fromRGB(70, 20, 26))
	end,
	shocked = function(g)
		dot(g, 0.36, 0.3, 0.12, 0.3)
		dot(g, 0.64, 0.3, 0.12, 0.3)
		dot(g, 0.5, 0.72, 0.1, 0.18, Color3.fromRGB(70, 20, 26))
	end,
	flat = function(g)
		dot(g, 0.37, 0.34, 0.07, 0.18)
		dot(g, 0.63, 0.34, 0.07, 0.18)
		dot(g, 0.5, 0.72, 0.22, 0.05)
	end,
	smug = function(g)
		dot(g, 0.37, 0.36, 0.1, 0.08)
		dot(g, 0.63, 0.36, 0.1, 0.08)
		dot(g, 0.55, 0.7, 0.22, 0.05, nil, -10)
	end,
	determined = function(g)
		dot(g, 0.37, 0.36, 0.07, 0.17)
		dot(g, 0.63, 0.36, 0.07, 0.17)
		dot(g, 0.36, 0.2, 0.14, 0.05, nil, 16)
		dot(g, 0.64, 0.2, 0.14, 0.05, nil, -16)
		dot(g, 0.5, 0.72, 0.2, 0.05)
	end,
	whisper = function(g)
		dot(g, 0.37, 0.34, 0.07, 0.18)
		dot(g, 0.63, 0.34, 0.07, 0.18)
		dot(g, 0.5, 0.72, 0.07, 0.09, Color3.fromRGB(70, 20, 26))
	end,
	strain = function(g)
		dot(g, 0.37, 0.36, 0.11, 0.05, nil, 12)
		dot(g, 0.63, 0.36, 0.11, 0.05, nil, -12)
		dot(g, 0.5, 0.72, 0.24, 0.09, Color3.fromRGB(70, 20, 26))
	end,
}

---------------------------------------------------------------------------
-- Actor objects
---------------------------------------------------------------------------

type PoseState = { from: CFrame, to: CFrame, start: number, dur: number }
type Osc = { axis: string, amp: number, freq: number, phase: number, stop: number }
type Motion = {
	from: CFrame,
	to: CFrame,
	start: number,
	dur: number,
	ease: Enum.EasingStyle,
	dir: Enum.EasingDirection,
	arc: number,
}

export type Actor = {
	id: string,
	model: Model,
	root: BasePart,
	humanoid: Humanoid?,
	animator: Animator?,
	scale: number,
	motors: { [string]: Motor6D },
	baseC0: { [string]: CFrame },
	pose: { [string]: PoseState },
	osc: { [string]: Osc },
	cf: CFrame,
	motion: Motion?,
	follow: (() -> CFrame)?,
	bobAmp: number,
	bobFreq: number,
	bobPhase: number,
	tremble: number,
	trembleStop: number,
	hop: { start: number, dur: number, height: number }?,
	walking: boolean,
	baseTrack: AnimationTrack?,
	baseName: string?,
	gesture: AnimationTrack?,
	tracks: { [string]: AnimationTrack },
	faceDecal: Decal?,
	facePlate: BasePart?,
	faceGui: Frame?,
	now: () -> number,
}

local function clock(): number
	return os.clock()
end

local function templates(): Folder?
	return ReplicatedStorage:FindFirstChild(FilmConfig.TEMPLATE_FOLDER) :: Folder?
end

function Actors.templateNames(): { string }
	local names = {}
	local folder = templates()
	if folder then
		for _, child in folder:GetChildren() do
			table.insert(names, child.Name)
		end
	end
	table.sort(names)
	return names
end

-- Spawns a clone of template `templateName` with its root at `rootCF`.
function Actors.spawn(id: string, templateName: string, rootCF: CFrame, parent: Instance, now: (() -> number)?): Actor?
	local folder = templates()
	local template = folder and folder:FindFirstChild(templateName)
	if not (template and template:IsA("Model")) then
		warn("[Film] Missing actor template: " .. templateName)
		return nil
	end
	local model = template:Clone()
	model.Name = "Actor_" .. id
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	local torso = model:FindFirstChild("Torso") :: BasePart?
	if not (root and torso) then
		model:Destroy()
		return nil
	end
	root.Anchored = true
	model:PivotTo(rootCF)
	model.Parent = parent

	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local animator = humanoid and humanoid:FindFirstChildOfClass("Animator")
	if humanoid and not animator then
		local a = Instance.new("Animator")
		a.Parent = humanoid
		animator = a
	end
	if humanoid then
		humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
		humanoid.PlatformStand = true -- no physics states fighting our CFrames
	end

	local motors: { [string]: Motor6D } = {}
	local baseC0: { [string]: CFrame } = {}
	for short, full in JOINT_NAMES do
		local m = torso:FindFirstChild(full)
		if m and m:IsA("Motor6D") then
			motors[short] = m
			baseC0[short] = m.C0
		end
	end

	local head = model:FindFirstChild("Head")
	local decal = head and head:FindFirstChild("face")

	local actor: Actor = {
		id = id,
		model = model,
		root = root,
		humanoid = humanoid,
		animator = animator :: Animator?,
		scale = torso.Size.Y / 2,
		motors = motors,
		baseC0 = baseC0,
		pose = {},
		osc = {},
		cf = rootCF,
		motion = nil,
		follow = nil,
		bobAmp = 0,
		bobFreq = 0.6,
		bobPhase = math.random() * math.pi * 2,
		tremble = 0,
		trembleStop = 0,
		hop = nil,
		walking = false,
		baseTrack = nil,
		baseName = nil,
		gesture = nil,
		tracks = {},
		faceDecal = if decal and decal:IsA("Decal") then decal else nil,
		facePlate = nil,
		faceGui = nil,
		now = now or clock,
	}
	return actor
end

function Actors.part(actor: Actor, name: string): BasePart?
	local p = actor.model:FindFirstChild(name)
	if p and p:IsA("BasePart") then
		return p
	end
	return nil
end

---------------------------------------------------------------------------
-- Animation layers
---------------------------------------------------------------------------

local function track(actor: Actor, name: string): AnimationTrack?
	if animStatus[name] == false then
		return nil
	end
	local existing = actor.tracks[name]
	if existing then
		return existing
	end
	local animator = actor.animator
	local id = Actors.ANIMS[name]
	if not (animator and id) then
		return nil
	end
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	local ok, t = pcall(function()
		return animator:LoadAnimation(animation)
	end)
	if not ok or not t then
		return nil
	end
	actor.tracks[name] = t
	return t
end

-- Looping base animation: "idle", "walk", "climb", "sit" or "none".
function Actors.setBase(actor: Actor, name: string, speed: number?)
	if actor.baseName == name and actor.baseTrack then
		actor.baseTrack:AdjustSpeed(speed or 1)
		return
	end
	if actor.baseTrack then
		actor.baseTrack:Stop(0.25)
		actor.baseTrack = nil
	end
	actor.baseName = name
	actor.walking = name == "walk"
	if name == "none" then
		return
	end
	local t = track(actor, name)
	if t then
		t.Looped = true
		t.Priority = if name == "idle" then Enum.AnimationPriority.Idle else Enum.AnimationPriority.Movement
		t:Play(0.25, 1, speed or 1)
		actor.baseTrack = t
	elseif name == "idle" then
		-- Fallback idle: a slow head sway.
		actor.osc.N = { axis = "z", amp = rad(4), freq = 0.35, phase = actor.bobPhase, stop = math.huge }
	end
end

-- One-shot gesture. Returns true if the built-in animation played.
function Actors.gesture(actor: Actor, name: string, speed: number?): boolean
	local t = track(actor, name)
	if not t then
		return false
	end
	if actor.gesture and actor.gesture ~= t then
		actor.gesture:Stop(0.15)
	end
	t.Looped = false
	t.Priority = Enum.AnimationPriority.Action
	t:Play(0.15, 1, speed or 1)
	actor.gesture = t
	return true
end

function Actors.stopGesture(actor: Actor)
	if actor.gesture then
		actor.gesture:Stop(0.2)
		actor.gesture = nil
	end
end

---------------------------------------------------------------------------
-- Pose layer
---------------------------------------------------------------------------

local function currentOffset(actor: Actor, joint: string, now: number): CFrame
	local p = actor.pose[joint]
	if not p then
		return CFrame.identity
	end
	local a = if p.dur <= 0 then 1 else math.clamp((now - p.start) / p.dur, 0, 1)
	a = TweenService:GetValue(a, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	return p.from:Lerp(p.to, a)
end

-- Eases into a named pose (joints not listed go back to rest).
function Actors.setPose(actor: Actor, poseName: string, dur: number?, keepOthers: boolean?)
	local pose = Actors.POSES[poseName]
	if not pose then
		warn("[Film] Unknown pose " .. poseName)
		return
	end
	local now = actor.now()
	for joint in actor.motors do
		local target = (pose :: any)[joint]
		if target or not keepOthers then
			actor.pose[joint] = {
				from = currentOffset(actor, joint, now),
				to = target or CFrame.identity,
				start = now,
				dur = dur or 0.35,
			}
		end
	end
end

-- Sets one joint offset directly (eased).
function Actors.setJoint(actor: Actor, joint: string, offset: CFrame, dur: number?)
	local now = actor.now()
	actor.pose[joint] = { from = currentOffset(actor, joint, now), to = offset, start = now, dur = dur or 0.3 }
end

-- Small oscillation on a joint. axis "x" | "y" | "z"; amp in degrees.
function Actors.oscillate(actor: Actor, joint: string, axis: string, ampDeg: number, freq: number, seconds: number?)
	actor.osc[joint] = {
		axis = axis,
		amp = rad(ampDeg),
		freq = freq,
		phase = 0,
		stop = if seconds then actor.now() + seconds else math.huge,
	}
end

function Actors.stopOscillate(actor: Actor, joint: string?)
	if joint then
		actor.osc[joint] = nil
	else
		table.clear(actor.osc)
	end
end

---------------------------------------------------------------------------
-- Root motion
---------------------------------------------------------------------------

function Actors.moveTo(
	actor: Actor,
	target: CFrame,
	dur: number,
	ease: Enum.EasingStyle?,
	dir: Enum.EasingDirection?,
	arc: number?
)
	actor.follow = nil
	actor.motion = {
		from = actor.cf,
		to = target,
		start = actor.now(),
		dur = math.max(dur, 0.01),
		ease = ease or Enum.EasingStyle.Sine,
		dir = dir or Enum.EasingDirection.InOut,
		arc = arc or 0,
	}
end

function Actors.setCFrame(actor: Actor, cf: CFrame)
	actor.motion = nil
	actor.follow = nil
	actor.cf = cf
end

-- A hop in place (on top of any other motion).
function Actors.hop(actor: Actor, height: number, dur: number)
	actor.hop = { start = actor.now(), dur = dur, height = height }
end

function Actors.isMoving(actor: Actor): boolean
	return actor.motion ~= nil
end

---------------------------------------------------------------------------
-- Looks
---------------------------------------------------------------------------

local function ensureFacePlate(actor: Actor): Frame?
	if actor.faceGui then
		return actor.faceGui
	end
	local head = actor.model:FindFirstChild("Head") :: BasePart?
	if not head then
		return nil
	end
	local s = actor.scale
	local plate = Instance.new("Part")
	plate.Name = "FacePlate"
	plate.Size = Vector3.new(1.15 * s, 0.95 * s, 0.05)
	plate.Transparency = 1
	plate.CanCollide = false
	plate.CanQuery = false
	plate.CanTouch = false
	plate.Massless = true
	plate.CFrame = head.CFrame * CFrame.new(0, 0.02 * s, -0.66 * s)
	plate.Parent = actor.model
	local weld = Instance.new("WeldConstraint")
	weld.Part0 = head
	weld.Part1 = plate
	weld.Parent = plate
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.LightInfluence = 0.6
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 120
	gui.Parent = plate
	local frame = Instance.new("Frame")
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundTransparency = 1
	frame.Parent = gui
	actor.facePlate = plate
	actor.faceGui = frame
	return frame
end

-- "smile" (classic decal), "shout", "shocked", "flat", "smug", "determined", "whisper", "strain".
function Actors.setFace(actor: Actor, kind: string)
	if kind == "smile" or kind == "happy" or not FACES[kind] then
		if actor.faceDecal then
			actor.faceDecal.Transparency = 0
		end
		if actor.faceGui then
			actor.faceGui.Visible = false
		end
		return
	end
	local frame = ensureFacePlate(actor)
	if not frame then
		return
	end
	frame:ClearAllChildren()
	FACES[kind](frame)
	frame.Visible = true
	if actor.faceDecal then
		actor.faceDecal.Transparency = 1
	end
end

-- Shows or hides Kai's foam finger (it falls off at the Ferris wheel).
function Actors.setFinger(actor: Actor, visible: boolean)
	for _, name in { "FoamPalm", "FoamFinger", "FoamThumb" } do
		local p = actor.model:FindFirstChild(name)
		if p and p:IsA("BasePart") then
			p.Transparency = if visible then 0 else 1
			local gui = p:FindFirstChildOfClass("SurfaceGui")
			if gui then
				gui.Enabled = visible
			end
		end
	end
end

-- Max's glove counter (in-engine digits).
function Actors.setCounter(actor: Actor, value: number)
	local screen = actor.model:FindFirstChild("GloveCounter")
	local digits = screen and screen:FindFirstChild("Digits", true)
	if digits and digits:IsA("TextLabel") then
		local n = math.floor(value)
		local text = tostring(n % 1000)
		if n >= 1000 then
			text = string.format("%d,%03d", math.floor(n / 1000), n % 1000)
		end
		digits.Text = text
	end
end

-- Fades the actor toward gray. level 0..1; dark = true drains toward charcoal.
function Actors.tint(actor: Actor, level: number, seconds: number, dark: boolean?)
	local info = TweenInfo.new(seconds, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	for _, d in actor.model:GetDescendants() do
		if d:IsA("BasePart") and d.Name ~= "HumanoidRootPart" and d.Name ~= "FacePlate" then
			local original = d:GetAttribute("FilmColor")
			if typeof(original) ~= "Color3" then
				original = d.Color
				d:SetAttribute("FilmColor", original)
			end
			local c = original :: Color3
			local l = 0.299 * c.R + 0.587 * c.G + 0.114 * c.B
			local target = if dark
				then Color3.fromRGB(58, 60, 68)
				else Color3.new(l * 0.85 + 0.08, l * 0.85 + 0.08, l * 0.85 + 0.1)
			TweenService:Create(d, info, { Color = c:Lerp(target, level) }):Play()
			if d.Material == Enum.Material.Neon and level > 0.5 then
				d.Material = Enum.Material.SmoothPlastic
			end
		elseif d:IsA("Decal") then
			TweenService:Create(d, info, { Color3 = Color3.new(1, 1, 1):Lerp(Color3.fromRGB(150, 150, 156), level) })
				:Play()
		elseif d:IsA("Light") then
			TweenService:Create(d, info, { Brightness = 0 }):Play()
		end
	end
end

-- Hides or shows the whole actor.
function Actors.setVisible(actor: Actor, visible: boolean)
	for _, d in actor.model:GetDescendants() do
		if d:IsA("BasePart") or d:IsA("Decal") then
			d.LocalTransparencyModifier = if visible then 0 else 1
		elseif d:IsA("SurfaceGui") then
			d.Enabled = visible
		end
	end
end

---------------------------------------------------------------------------
-- Per-frame update
---------------------------------------------------------------------------

local function axisAngles(axis: string, a: number): CFrame
	if axis == "x" then
		return Angles(a, 0, 0)
	elseif axis == "y" then
		return Angles(0, a, 0)
	end
	return Angles(0, 0, a)
end

function Actors.update(actor: Actor, now: number)
	-- Root.
	local m = actor.motion
	if m then
		local a = math.clamp((now - m.start) / m.dur, 0, 1)
		local e = TweenService:GetValue(a, m.ease, m.dir)
		local cf = m.from:Lerp(m.to, e)
		if m.arc ~= 0 then
			cf = cf + Vector3.new(0, 4 * m.arc * a * (1 - a), 0)
		end
		actor.cf = cf
		if a >= 1 then
			actor.cf = m.to
			actor.motion = nil
		end
	elseif actor.follow then
		local ok, cf = pcall(actor.follow)
		if ok and cf then
			actor.cf = cf
		end
	end

	local cf = actor.cf
	if actor.bobAmp > 0 then
		cf = cf + Vector3.new(0, math.sin(now * actor.bobFreq * math.pi * 2 + actor.bobPhase) * actor.bobAmp, 0)
	end
	local hop = actor.hop
	if hop then
		local a = (now - hop.start) / hop.dur
		if a >= 1 then
			actor.hop = nil
		elseif a > 0 then
			cf = cf + Vector3.new(0, 4 * hop.height * a * (1 - a), 0)
		end
	end
	if actor.tremble > 0 then
		if now > actor.trembleStop then
			actor.tremble = 0
		else
			local t = now * 31
			cf = cf * CFrame.new(math.sin(t) * actor.tremble, math.cos(t * 1.3) * actor.tremble * 0.5, 0)
		end
	end
	actor.root.CFrame = cf

	-- Joints: pose offset, procedural walk fallback, oscillations.
	local walkFallback = actor.walking and actor.baseTrack == nil
	for joint, motor in actor.motors do
		local offset = currentOffset(actor, joint, now)
		if walkFallback and joint ~= "N" then
			local swing = math.sin(now * 9) * rad(32)
			-- Right arm forward with the left leg, and the other way round.
			local sign = if joint == "RS" or joint == "LS" then 1 else -1
			offset = offset * Angles(0, 0, swing * sign)
		end
		local o = actor.osc[joint]
		if o then
			if now > o.stop then
				actor.osc[joint] = nil
			else
				offset = offset * axisAngles(o.axis, math.sin(now * o.freq * math.pi * 2 + o.phase) * o.amp)
			end
		end
		motor.C0 = actor.baseC0[joint] * offset
	end
end

function Actors.destroy(actor: Actor)
	for _, t in actor.tracks do
		pcall(function()
			t:Stop(0)
		end)
	end
	actor.model:Destroy()
end

return Actors
