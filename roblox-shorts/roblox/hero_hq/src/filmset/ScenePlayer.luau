--[[
	ScenePlayer (client)
	--------------------
	Runs one scene from FilmSet.Scenes:

	  local ctx = ScenePlayer.prepare(scene)   -- actors, props, camera on frame 0, clean frame on
	  ScenePlayer.run(ctx)                     -- plays the timeline (blocks for scene.duration)
	  ScenePlayer.cleanup(ctx)                 -- removes everything, gives the camera back

	ScenePlayer.stop() ends the running scene at the next frame.

	Scene data (see Scenes.luau):
	  duration  seconds (including 1 s handles at both ends)
	  wheel     true: hold the Ferris wheel still and hide its real top cart
	  setup     function(ctx) that builds scene-only props (ctx.props / ctx.carts)
	  actors    { id, template, at, face, air?, pose?, face?, base?, finger?, bob?, sit?, fluff?, gray? }
	  crowds    { group, count, center, size, face, base?, seed?, kids?, templates? }
	  actions   { t, a = id | {ids} | "group*", act = "walk" | ... , ... } or { t, run = function(ctx) }
	  camera    { { at, keys = { {t, pos, look, fov?, ease?} }, shake? }, ... } (each entry is a cut)

	Points (`at`, `face`, `to`, camera pos/look) may be a Vector3, a function(ctx),
	or { actor = id, part = "Head", offset = Vector3?, local = CFrame? }.
	Ground points get their height from a downward raycast.
]]

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local Actors = require(script.Parent.Actors)
local CameraRig = require(script.Parent.CameraRig)
local CleanFrame = require(script.Parent.CleanFrame)
local FilmConfig = require(script.Parent.FilmConfig)
local Props = require(script.Parent.Props)

local ScenePlayer = {}

local RENDER_STEP = "HeroHQ_FilmScene"

type Actor = Actors.Actor

export type Context = {
	scene: any,
	folder: Folder,
	actors: { [string]: Actor },
	order: { string },
	groups: { [string]: { string } },
	props: { [string]: any },
	carts: { [string]: Props.FerrisCart },
	ticks: { (number) -> boolean? },
	rng: Random,
	t: number,
	t0: number,
	started: boolean,
	stopped: boolean,
	failed: string?,
	saved: { cameraType: Enum.CameraType, fov: number, cf: CFrame }?,
	cleaned: boolean,
	shake: { start: number, dur: number, amp: number }?,
	-- helpers for scene code
	point: (Context, any) -> Vector3,
	actor: (Context, string) -> Actor?,
	every: (Context, (number) -> boolean?) -> (),
	ground: (Context, number, number) -> number,
	impact: (Context, number?, number?) -> (),
}

local current: Context? = nil

---------------------------------------------------------------------------
-- Helpers
---------------------------------------------------------------------------

local function raycastParams(ctx: Context): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclude: { Instance } = { ctx.folder }
	for _, name in { "HeroNPCs", "HeroHQ_MyGlowQuests", "ActivePets" } do
		local f = workspace:FindFirstChild(name)
		if f then
			table.insert(exclude, f)
		end
	end
	for _, player in Players:GetPlayers() do
		if player.Character then
			table.insert(exclude, player.Character)
		end
	end
	params.FilterDescendantsInstances = exclude
	params.IgnoreWater = true
	return params
end

local function groundY(ctx: Context, x: number, z: number): number
	local hit = workspace:Raycast(Vector3.new(x, 300, z), Vector3.new(0, -400, 0), raycastParams(ctx))
	return if hit then hit.Position.Y else 0
end

local function resolvePoint(ctx: Context, spec: any): Vector3
	local kind = typeof(spec)
	if kind == "Vector3" then
		return spec
	elseif kind == "function" then
		return spec(ctx)
	elseif kind == "table" then
		if spec.actor then
			local actor = ctx.actors[spec.actor]
			if not actor then
				return Vector3.zero
			end
			local part = if spec.part then Actors.part(actor, spec.part) else actor.root
			local cf = if part then part.CFrame else actor.root.CFrame
			if spec["local"] then
				cf = cf * spec["local"]
			end
			return cf.Position + (spec.offset or Vector3.zero)
		elseif spec.prop then
			local p = ctx.props[spec.prop]
			local pos = if typeof(p) == "Instance" and p:IsA("Model")
				then p:GetPivot().Position
				elseif typeof(p) == "Instance" and p:IsA("BasePart") then p.Position
				else Vector3.zero
			return pos + (spec.offset or Vector3.zero)
		elseif spec.mix then
			local a = resolvePoint(ctx, spec.mix[1])
			local b = resolvePoint(ctx, spec.mix[2])
			return a:Lerp(b, spec.w or 0.5) + (spec.offset or Vector3.zero)
		end
	end
	return Vector3.zero
end

-- Root CFrame for an actor standing at ground point `at`, facing `face`.
local function standCF(ctx: Context, at: Vector3, face: Vector3?, scale: number, air: number?, ground: boolean?): CFrame
	local y: number
	if air then
		y = air
	elseif ground == false then
		y = at.Y + 3 * scale
	else
		y = groundY(ctx, at.X, at.Z) + 3 * scale
	end
	local pos = Vector3.new(at.X, y, at.Z)
	local look = face or (pos + Vector3.new(0, 0, 1))
	local flat = Vector3.new(look.X, y, look.Z)
	if (flat - pos).Magnitude < 1e-3 then
		flat = pos + Vector3.new(0, 0, 1)
	end
	return CFrame.lookAt(pos, flat)
end

local function ids(ctx: Context, a: any): { string }
	if type(a) == "table" then
		local out = {}
		for _, v in a do
			for _, id in ids(ctx, v) do
				table.insert(out, id)
			end
		end
		return out
	elseif type(a) == "string" then
		if string.sub(a, -1) == "*" then
			return ctx.groups[string.sub(a, 1, -2)] or {}
		elseif a == "all" then
			return ctx.order
		end
		return { a }
	end
	return {}
end

local function every(ctx: Context, fn: (number) -> boolean?)
	table.insert(ctx.ticks, fn)
end

---------------------------------------------------------------------------
-- Actions
---------------------------------------------------------------------------

type Action = { [string]: any }
type Handler = (Context, Actor, Action) -> ()

local function facingCF(cf: CFrame, look: Vector3): CFrame
	local pos = cf.Position
	local flat = Vector3.new(look.X, pos.Y, look.Z)
	if (flat - pos).Magnitude < 1e-3 then
		return cf
	end
	return CFrame.lookAt(pos, flat)
end

local function easing(name: string?): (Enum.EasingStyle, Enum.EasingDirection)
	if name == "linear" then
		return Enum.EasingStyle.Linear, Enum.EasingDirection.InOut
	elseif name == "out" then
		return Enum.EasingStyle.Quad, Enum.EasingDirection.Out
	elseif name == "in" then
		return Enum.EasingStyle.Quad, Enum.EasingDirection.In
	elseif name == "back" then
		return Enum.EasingStyle.Back, Enum.EasingDirection.Out
	end
	return Enum.EasingStyle.Sine, Enum.EasingDirection.InOut
end

local function doWalk(ctx: Context, actor: Actor, act: Action, running: boolean)
	local target = resolvePoint(ctx, act.to)
	local finalCF = standCF(ctx, target, nil, actor.scale, nil, act.ground)
	local from = actor.cf.Position
	local dir = Vector3.new(finalCF.X - from.X, 0, finalCF.Z - from.Z)
	if dir.Magnitude > 0.05 then
		finalCF = CFrame.lookAt(finalCF.Position, finalCF.Position + dir.Unit)
		actor.cf = CFrame.lookAt(from, from + dir.Unit)
	end
	local speed = act.speed or (if running then 16 else 8)
	local dur = act.dur or math.max(dir.Magnitude / speed, 0.2)
	Actors.moveTo(actor, finalCF, dur, Enum.EasingStyle.Linear, Enum.EasingDirection.InOut)
	Actors.setBase(actor, "walk", act.animSpeed or (if running then 1.8 else speed / 8))
	local stopAt = ctx.t + dur
	every(ctx, function(t)
		if t >= stopAt then
			if actor.baseName == "walk" then
				Actors.setBase(actor, act.after or "idle")
			end
			if act.face then
				actor.cf = facingCF(actor.cf, resolvePoint(ctx, act.face))
			end
			return true
		end
		return nil
	end)
end

local HANDLERS: { [string]: Handler } = {
	idle = function(_ctx, actor, act)
		Actors.stopGesture(actor)
		Actors.setBase(actor, "idle", act.speed)
		if act.pose ~= false then
			Actors.setPose(actor, act.pose or "rest", act.dur)
		end
	end,
	walk = function(ctx, actor, act)
		doWalk(ctx, actor, act, false)
	end,
	run = function(ctx, actor, act)
		doWalk(ctx, actor, act, true)
	end,
	-- Generic root move (fly, dive, rise, slide). `to` is a world point for the
	-- root (or a ground point with ground = true); `lean` tips the body (deg).
	move = function(ctx, actor, act)
		local target = resolvePoint(ctx, act.to)
		local cf: CFrame
		if act.ground then
			cf = standCF(ctx, target, nil, actor.scale)
		else
			cf = CFrame.new(target) * actor.cf.Rotation
		end
		if act.face then
			cf = facingCF(cf, resolvePoint(ctx, act.face))
		end
		if act.lean then
			cf = cf * CFrame.Angles(math.rad(-act.lean), 0, 0)
		end
		local style, dir = easing(act.ease)
		Actors.moveTo(actor, cf, act.dur or 1, style, dir, act.arc)
	end,
	face = function(ctx, actor, act)
		local target = facingCF(actor.cf, resolvePoint(ctx, act.to or act.face))
		Actors.moveTo(actor, target, act.dur or 0.35, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut)
	end,
	wave = function(_ctx, actor, act)
		if not Actors.gesture(actor, "wave", act.speed) then
			Actors.setPose(actor, "waveFallback", 0.25, true)
			Actors.oscillate(actor, "RS", "x", 22, 2, act.dur or 1.6)
			task.delay(act.dur or 1.6, function()
				Actors.setPose(actor, "rest", 0.3, false)
			end)
		end
	end,
	point = function(_ctx, actor, act)
		if act.pose then
			Actors.stopGesture(actor)
			Actors.setPose(actor, act.pose, act.dur or 0.3, true)
		elseif not Actors.gesture(actor, "point", act.speed) then
			Actors.setPose(actor, "point", act.dur or 0.3, true)
		end
	end,
	cheer = function(_ctx, actor, act)
		if act.anim and Actors.gesture(actor, "cheer", act.speed) then
			return
		end
		Actors.setPose(actor, "cheer", 0.25, true)
		Actors.oscillate(actor, "RS", "z", 10, 2.2, act.dur)
		Actors.oscillate(actor, "LS", "z", 10, 2.2, act.dur)
	end,
	jump = function(_ctx, actor, act)
		Actors.gesture(actor, "jump", act.speed)
		Actors.hop(actor, act.height or 1.6, act.dur or 0.55)
	end,
	-- Jumps up and down with arms up, sparkling.
	celebrate = function(ctx, actor, act)
		Actors.setPose(actor, "cheer", 0.2, true)
		local hops = act.hops or 3
		for i = 0, hops - 1 do
			task.delay(i * 0.6, function()
				if not ctx.stopped then
					Actors.hop(actor, act.height or 1.4, 0.5)
				end
			end)
		end
		if act.sparkle ~= false then
			local torso = Actors.part(actor, "Torso")
			if torso then
				Props.sparkle(ctx.folder, torso, hops * 0.6, 18)
			end
		end
	end,
	sit = function(_ctx, actor, act)
		Actors.stopGesture(actor)
		Actors.setBase(actor, "sit")
		if actor.baseTrack == nil then
			Actors.setPose(actor, "sit", 0.3, true) -- fallback: legs forward
		end
		if act.drop ~= false then
			local cf = actor.cf - Vector3.new(0, (act.drop or 1.35) * actor.scale, 0)
			Actors.moveTo(actor, cf, 0.3)
		end
	end,
	lookUp = function(_ctx, actor, act)
		Actors.setJoint(actor, "N", CFrame.Angles(math.rad(-(act.deg or 35)), 0, 0), act.dur or 0.4)
	end,
	-- Head turn: +deg = to the actor's left; pitch +down / -up.
	look = function(_ctx, actor, act)
		Actors.setJoint(actor, "N", CFrame.Angles(math.rad(act.pitch or 0), 0, math.rad(act.deg or 0)), act.dur or 0.35)
	end,
	-- Head shake ("no", or booing) or a full-body tremble (body = true).
	shake = function(_ctx, actor, act)
		if act.body then
			actor.tremble = act.amp or 0.08
			actor.trembleStop = actor.now() + (act.dur or 1.5)
			Actors.oscillate(actor, "RS", "z", act.armAmp or 6, 9, act.dur or 1.5)
			Actors.oscillate(actor, "LS", "z", act.armAmp or 6, 9, act.dur or 1.5)
		else
			Actors.oscillate(actor, "N", "z", act.deg or 14, act.freq or 3, act.dur or 1.2)
		end
	end,
	-- Cupped hands, shouting face, gray puff above the head.
	boo = function(ctx, actor, act)
		if act.pose ~= false then
			Actors.setPose(actor, "cupHands", 0.25, true)
		end
		Actors.setFace(actor, "shout")
		Actors.oscillate(actor, "N", "z", 8, 2.5, act.dur or 2)
		local puffs = act.puffs or 2
		for i = 0, puffs - 1 do
			task.delay(i * (act.every or 0.7), function()
				if ctx.stopped then
					return
				end
				local head = Actors.part(actor, "Head")
				if head then
					local drift = if act.toward
						then (resolvePoint(ctx, act.toward) - head.Position).Unit * 5 + Vector3.new(0, 2, 0)
						else Vector3.new(0, 4, 0)
					Props.booPuff(ctx.folder, head.Position + Vector3.new(0, 1.4 * actor.scale, 0), drift)
				end
			end)
		end
	end,
	-- Hangs from a point by one arm. `from` is a point spec (e.g. the cart's bar).
	hang = function(ctx, actor, act)
		Actors.stopGesture(actor)
		Actors.setBase(actor, "none")
		local s = actor.scale
		local armSide = act.arm or "L"
		Actors.setPose(actor, if armSide == "L" then "hangL" else "fingerUp", act.dur or 0.25, false)
		Actors.oscillate(actor, "RH", "z", act.kick or 18, 1.3)
		Actors.oscillate(actor, "LH", "z", -(act.kick or 18), 1.3)
		if act.flail ~= false and armSide == "L" then
			Actors.oscillate(actor, "RS", "x", 25, 1.7)
		end
		local dir = act.facing or Vector3.new(0, 0, 1)
		local startCF = actor.cf
		local t0 = ctx.t
		actor.motion = nil
		actor.follow = function()
			local grip = resolvePoint(ctx, act.from)
			local swing = math.sin(ctx.t * 1.4) * math.rad(act.sway or 4)
			local basis = CFrame.lookAt(Vector3.zero, dir) * CFrame.Angles(0, 0, swing)
			local side = if armSide == "L" then -basis.RightVector else basis.RightVector
			local pos = grip - side * 1.5 * s - basis.UpVector * 1.9 * s
			local target = CFrame.lookAt(pos, pos + dir) * CFrame.Angles(0, 0, swing)
			if act.blend and ctx.t - t0 < act.blend then
				local a = (ctx.t - t0) / act.blend
				return startCF:Lerp(target, TweenService:GetValue(a, Enum.EasingStyle.Quad, Enum.EasingDirection.In))
			end
			return target
		end
	end,
	climb = function(_ctx, actor, act)
		Actors.setBase(actor, if act.stop then "idle" else "climb", act.speed)
		if actor.baseTrack == nil and not act.stop then
			Actors.setPose(actor, "climb", 0.2, false)
			Actors.oscillate(actor, "RS", "z", 18, 1.6, act.dur)
			Actors.oscillate(actor, "LS", "z", 18, 1.6, act.dur)
		end
	end,
	pose = function(_ctx, actor, act)
		Actors.setPose(actor, act.pose, act.dur, act.keep)
	end,
	expr = function(_ctx, actor, act)
		Actors.setFace(actor, act.face)
	end,
	gray = function(_ctx, actor, act)
		Actors.tint(actor, act.level or 1, act.dur or 2, act.dark)
	end,
	finger = function(_ctx, actor, act)
		Actors.setFinger(actor, act.show ~= false)
	end,
	float = function(_ctx, actor, act)
		actor.bobAmp = act.amp or 0.25
		actor.bobFreq = act.freq or 0.5
	end,
	sparkle = function(ctx, actor, act)
		local part = Actors.part(actor, act.part or "Torso")
		if part then
			Props.sparkle(ctx.folder, part, act.dur or 2, act.rate)
		end
	end,
	spark = function(ctx, actor, _act)
		local torso = Actors.part(actor, "Torso")
		if torso then
			Props.goldSpark(ctx.folder, torso)
		end
	end,
	fluff = function(_ctx, actor, _act)
		local head = Actors.part(actor, "Head")
		local torso = Actors.part(actor, "Torso")
		if head and torso then
			Props.fluff(actor.model, head, torso)
		end
	end,
	-- Follows another actor (carried): offset is in the carrier's root space.
	attach = function(ctx, actor, act)
		local carrier = ctx.actors[act.to]
		if not carrier then
			return
		end
		local rel = act.offset or CFrame.new(1.4, 0.2, -0.8)
		actor.motion = nil
		actor.follow = function()
			return carrier.root.CFrame * rel
		end
	end,
	detach = function(_ctx, actor, _act)
		actor.follow = nil
		actor.motion = nil
	end,
	counter = function(ctx, actor, act)
		local from, to, dur = act.from or 4812, act.to or 4830, act.dur or 3
		local start = ctx.t
		Actors.setCounter(actor, from)
		every(ctx, function(t)
			local a = math.clamp((t - start) / dur, 0, 1)
			Actors.setCounter(actor, from + (to - from) * a)
			return a >= 1
		end)
	end,
	visible = function(_ctx, actor, act)
		Actors.setVisible(actor, act.show ~= false)
	end,
}

ScenePlayer.ACTIONS = HANDLERS

local function runAction(ctx: Context, act: Action)
	if act.run then
		local ok, err = pcall(act.run, ctx)
		if not ok then
			warn(string.format("[Film] %s @%.2fs custom step failed: %s", ctx.scene.id, act.t, tostring(err)))
		end
		return
	end
	local handler = HANDLERS[act.act]
	if not handler then
		warn("[Film] Unknown action " .. tostring(act.act))
		return
	end
	local list = ids(ctx, act.a)
	for i, id in list do
		local actor = ctx.actors[id]
		if actor then
			local delay = 0
			if act.jitter and #list > 1 then
				delay = ctx.rng:NextNumber(0, act.jitter)
			elseif act.stagger then
				delay = (i - 1) * act.stagger
			end
			local function go()
				if ctx.stopped then
					return
				end
				local ok, err = pcall(handler, ctx, actor, act)
				if not ok then
					warn(string.format("[Film] %s %s(%s) failed: %s", ctx.scene.id, act.act, id, tostring(err)))
				end
			end
			if delay > 0 then
				task.delay(delay, go)
			else
				go()
			end
		end
	end
end

---------------------------------------------------------------------------
-- Camera
---------------------------------------------------------------------------

local function cameraAt(ctx: Context, t: number): (CFrame?, number?)
	local cams = ctx.scene.camera
	if not cams or #cams == 0 then
		return nil, nil
	end
	local cut = cams[1]
	for _, c in cams do
		if t >= (c.at or 0) then
			cut = c
		end
	end
	local local_t = t - (cut.at or 0)
	if cut.preset then
		local d = cut.dur or 5
		return CameraRig.evaluate(cut.preset, local_t / d)
	end
	local cf, fov = CameraRig.sampleKeys(cut.keys, local_t, function(spec)
		return resolvePoint(ctx, spec)
	end)
	return cf, fov or cut.fov
end

local function applyCamera(ctx: Context, t: number, now: number)
	local camera = workspace.CurrentCamera
	local cf, fov = cameraAt(ctx, t)
	if not cf then
		return
	end
	local shake = ctx.shake
	if shake then
		local a = (now - shake.start) / shake.dur
		if a >= 1 then
			ctx.shake = nil
		elseif a >= 0 then
			local k = shake.amp * (1 - a)
			cf = cf * CFrame.new(math.sin(now * 61) * k, math.cos(now * 47) * k, 0)
		end
	end
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = cf
	if fov then
		camera.FieldOfView = fov
	end
end

---------------------------------------------------------------------------
-- Prepare / run / cleanup
---------------------------------------------------------------------------

local function newContext(scene: any, folder: Folder): Context
	local ctx = {
		scene = scene,
		folder = folder,
		actors = {},
		order = {},
		groups = {},
		props = {},
		carts = {},
		ticks = {},
		rng = Random.new(scene.seed or 7),
		t = 0,
		t0 = os.clock(),
		started = false,
		stopped = false,
		failed = nil,
		saved = nil,
		cleaned = false,
		shake = nil,
	} :: any
	ctx.point = function(self: Context, spec: any): Vector3
		return resolvePoint(self, spec)
	end
	ctx.actor = function(self: Context, id: string): Actor?
		return self.actors[id]
	end
	ctx.every = function(self: Context, fn: (number) -> boolean?)
		every(self, fn)
	end
	ctx.ground = function(self: Context, x: number, z: number): number
		return groundY(self, x, z)
	end
	ctx.impact = function(self: Context, amp: number?, dur: number?)
		self.shake = { start = os.clock(), dur = dur or 0.35, amp = amp or 0.3 }
	end
	return ctx :: Context
end

local function addActor(ctx: Context, spec: any)
	local folder = ReplicatedStorage:FindFirstChild(FilmConfig.TEMPLATE_FOLDER)
	local template = folder and folder:FindFirstChild(spec.template)
	local scale = 1
	local torso = template and template:FindFirstChild("Torso")
	if torso and torso:IsA("BasePart") then
		scale = torso.Size.Y / 2
	end
	local at = resolvePoint(ctx, spec.at)
	local face = if spec.face then resolvePoint(ctx, spec.face) else nil
	local cf: CFrame
	if spec.cf then
		cf = if typeof(spec.cf) == "function" then spec.cf(ctx) else spec.cf
	else
		cf = standCF(ctx, at, face, scale, spec.air, spec.ground)
	end
	local actor = Actors.spawn(spec.id, spec.template, cf, ctx.folder, function()
		return os.clock()
	end)
	if not actor then
		return
	end
	ctx.actors[spec.id] = actor
	table.insert(ctx.order, spec.id)
	if spec.group then
		ctx.groups[spec.group] = ctx.groups[spec.group] or {}
		table.insert(ctx.groups[spec.group], spec.id)
	end
	if spec.finger == false then
		Actors.setFinger(actor, false)
	end
	if spec.pose then
		Actors.setPose(actor, spec.pose, 0)
	end
	if spec.expr then
		Actors.setFace(actor, spec.expr)
	end
	if spec.bob then
		actor.bobAmp = spec.bob
		actor.bobFreq = spec.bobFreq or 0.5
	end
	if spec.seat then
		-- Sitting on a bench whose top is at Y = spec.seat.
		Actors.setPose(actor, "sit", 0, true)
		actor.cf = CFrame.new(actor.cf.X, spec.seat + actor.scale, actor.cf.Z) * actor.cf.Rotation
	elseif spec.sit then
		-- Sitting on the ground.
		Actors.setPose(actor, "sit", 0, true)
		actor.cf = actor.cf - Vector3.new(0, 1.35 * actor.scale, 0)
	end
	if spec.fluff then
		local head = Actors.part(actor, "Head")
		local t = Actors.part(actor, "Torso")
		if head and t then
			Props.fluff(actor.model, head, t)
		end
	end
	if spec.gray then
		Actors.tint(actor, spec.gray, 0.01, spec.dark)
	end
	if spec.counter then
		Actors.setCounter(actor, spec.counter)
	end
	Actors.setBase(actor, spec.base or "idle")
	Actors.update(actor, os.clock())
end

local function addCrowd(ctx: Context, crowd: any)
	local rng = Random.new(crowd.seed or 11)
	local count = crowd.count or 10
	local size: Vector2 = crowd.size or Vector2.new(12, 6)
	local center = resolvePoint(ctx, crowd.center)
	local face = if crowd.face then resolvePoint(ctx, crowd.face) else nil
	local templates = crowd.templates
	if not templates then
		templates = {}
		local kids = crowd.kids or 0.4
		for i = 1, 8 do
			table.insert(templates, "ExtraA" .. i)
		end
		for i = 1, math.max(1, math.floor(8 * kids / (1 - kids + 1e-3))) do
			table.insert(templates, "ExtraK" .. ((i - 1) % 8 + 1))
		end
	end
	local cols = math.max(1, math.ceil(math.sqrt(count * size.X / math.max(size.Y, 0.1))))
	local rows = math.ceil(count / cols)
	local offset = rng:NextInteger(0, #templates - 1)
	for i = 1, count do
		local c = (i - 1) % cols
		local r = math.floor((i - 1) / cols)
		local x = (if cols > 1 then c / (cols - 1) - 0.5 else 0) * size.X + rng:NextNumber(-0.6, 0.6)
		local z = (if rows > 1 then r / (rows - 1) - 0.5 else 0) * size.Y + rng:NextNumber(-0.5, 0.5)
		local pos = center + Vector3.new(x, 0, z)
		local lookAt = face or (pos + Vector3.new(0, 0, -1))
		lookAt = lookAt + Vector3.new(rng:NextNumber(-2, 2), 0, rng:NextNumber(-2, 2))
		addActor(ctx, {
			id = crowd.group .. i,
			group = crowd.group,
			template = templates[(i + offset - 1) % #templates + 1],
			at = pos,
			face = lookAt,
			base = crowd.base,
			pose = crowd.pose,
			sit = crowd.sit,
			seat = crowd.seat,
			ground = crowd.ground,
		})
	end
end

-- Hides the real top Ferris cart (the scene brings its own) on this client.
local function hideRealTopCart()
	local world = workspace:FindFirstChild("Brightville")
	local wheel = world and world:FindFirstChild("FerrisWheel", true)
	local carts = wheel and wheel:FindFirstChild("Carts")
	if not carts then
		return
	end
	for _, cart in carts:GetChildren() do
		local a0 = cart:GetAttribute("Angle0")
		if type(a0) == "number" and math.abs(a0 - FilmConfig.TOP_CART_ANGLE0) < 0.01 then
			CleanFrame.hideParts(cart)
		end
	end
end

function ScenePlayer.prepare(scene: any): Context
	Actors.preload()
	local old = workspace:FindFirstChild(FilmConfig.SCENE_FOLDER)
	if old then
		old:Destroy()
	end
	local folder = Instance.new("Folder")
	folder.Name = FilmConfig.SCENE_FOLDER
	folder.Parent = workspace

	local ctx = newContext(scene, folder)
	current = ctx

	CleanFrame.enter()
	ctx.cleaned = true
	if scene.wheel then
		workspace:SetAttribute(FilmConfig.WHEEL_ATTRIBUTE, FilmConfig.WHEEL_HOLD_ANGLE) -- local, instant; the server sets it too
		hideRealTopCart()
	end

	if scene.setup then
		local ok, err = pcall(scene.setup, ctx)
		if not ok then
			warn("[Film] " .. scene.id .. " setup failed: " .. tostring(err))
		end
	end
	for _, spec in scene.actors or {} do
		local ok, err = pcall(addActor, ctx, spec)
		if not ok then
			warn("[Film] " .. scene.id .. " actor " .. tostring(spec.id) .. ": " .. tostring(err))
		end
	end
	for _, crowd in scene.crowds or {} do
		local ok, err = pcall(addCrowd, ctx, crowd)
		if not ok then
			warn("[Film] " .. scene.id .. " crowd " .. tostring(crowd.group) .. ": " .. tostring(err))
		end
	end
	if scene.ready then
		local ok, err = pcall(scene.ready, ctx)
		if not ok then
			warn("[Film] " .. scene.id .. " ready failed: " .. tostring(err))
		end
	end

	-- Camera on the first frame, held still until run().
	local camera = workspace.CurrentCamera
	ctx.saved = { cameraType = camera.CameraType, fov = camera.FieldOfView, cf = camera.CFrame }
	local now = os.clock()
	pcall(RunService.UnbindFromRenderStep, RunService, RENDER_STEP)
	RunService:BindToRenderStep(RENDER_STEP, Enum.RenderPriority.Camera.Value + 1, function()
		local tNow = os.clock()
		local t = if ctx.started then tNow - ctx.t0 else 0
		ctx.t = t
		for _, id in ctx.order do
			Actors.update(ctx.actors[id], tNow)
		end
		applyCamera(ctx, t, tNow)
	end)
	applyCamera(ctx, 0, now)
	return ctx
end

-- Plays the timeline. Returns when the scene ends or is stopped.
function ScenePlayer.run(ctx: Context): boolean
	local scene = ctx.scene
	local actions = table.clone(scene.actions or {})
	table.sort(actions, function(a, b)
		return a.t < b.t
	end)
	local nextAction = 1
	ctx.t0 = os.clock()
	ctx.started = true
	-- Actor clocks follow real time; their timers are relative to os.clock().
	while not ctx.stopped do
		local t = os.clock() - ctx.t0
		ctx.t = t
		while nextAction <= #actions and actions[nextAction].t <= t do
			runAction(ctx, actions[nextAction])
			nextAction += 1
		end
		for i = #ctx.ticks, 1, -1 do
			local ok, done = pcall(ctx.ticks[i], t)
			if not ok or done then
				table.remove(ctx.ticks, i)
				if not ok then
					warn("[Film] " .. scene.id .. " tick failed: " .. tostring(done))
				end
			end
		end
		if t >= scene.duration then
			break
		end
		RunService.RenderStepped:Wait()
	end
	return not ctx.stopped
end

-- Removes the scene. The F2 auto-run holds its own clean-frame level, so the
-- picture stays clean (and black) between scenes.
function ScenePlayer.cleanup(ctx: Context)
	ctx.stopped = true
	pcall(RunService.UnbindFromRenderStep, RunService, RENDER_STEP)
	if ctx.folder then
		ctx.folder:Destroy()
	end
	if ctx.scene.wheel then
		workspace:SetAttribute(FilmConfig.WHEEL_ATTRIBUTE, nil)
	end
	local camera = workspace.CurrentCamera
	if ctx.saved then
		camera.FieldOfView = ctx.saved.fov
		camera.CameraType = Enum.CameraType.Custom
		local character = Players.LocalPlayer and Players.LocalPlayer.Character
		local humanoid = character and character:FindFirstChildOfClass("Humanoid")
		if humanoid then
			camera.CameraSubject = humanoid
		end
		ctx.saved = nil
	end
	if ctx.cleaned then
		CleanFrame.exit()
		ctx.cleaned = false
	end
	if current == ctx then
		current = nil
	end
end

function ScenePlayer.stop()
	if current then
		current.stopped = true
	end
end

-- Cleans up whatever scene is current (used after an error in prepare()).
function ScenePlayer.abort()
	if current then
		ScenePlayer.cleanup(current)
	end
end

function ScenePlayer.isRunning(): boolean
	return current ~= nil
end

return ScenePlayer
