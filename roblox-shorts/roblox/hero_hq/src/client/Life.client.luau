--[[
	Life (client)
	-------------
	The client half of src/server/world/Life.luau:

	  * plays the townspeople's animations on each NPC's Animator (local only,
	    only for NPCs within ANIM_RANGE of the camera, checked at 10 Hz):
	    walk / idle / sit / dance from the "Pose" attribute and the root's
	    velocity, one-shot gestures from "Gesture" + "GestureN"
	  * moves the traffic every frame from each vehicle's "State" attribute
	    (distance along the loop, speed, time) with BulkMoveTo, wheels spinning
	  * swings the kid on the swing, throws the ball between the two kids
	  * plays the event effects (fireworks + confetti over the giant screen,
	    balloon release) and one-shot sounds (birds, pops, fanfare)

	Everything here is local and decorative. Nothing is clickable. When the
	server hides BrightvilleLife for filming (FilmScene), all of this stops.
]]

local Debris = game:GetService("Debris")
local RunService = game:GetService("RunService")
local SoundService = game:GetService("SoundService")
local TweenService = game:GetService("TweenService")

local ROOT_NAME = "BrightvilleLife"
local ANIM_RANGE = 170
local V = Vector3.new

-- Roblox's own R6 animations (the ones the default R6 Animate script uses).
local ANIM_IDS = {
	idle = "rbxassetid://180435571",
	walk = "rbxassetid://180426354",
	sit = "rbxassetid://178130996",
	wave = "rbxassetid://128777973",
	point = "rbxassetid://128853357",
	cheer = "rbxassetid://129423030",
	laugh = "rbxassetid://129423131",
	dance = "rbxassetid://182435998",
	dance2 = "rbxassetid://182491037",
}
local BASE_PRIORITY = {
	idle = Enum.AnimationPriority.Idle,
	walk = Enum.AnimationPriority.Movement,
	sit = Enum.AnimationPriority.Movement,
	dance = Enum.AnimationPriority.Movement,
	dance2 = Enum.AnimationPriority.Movement,
}

local animations: { [string]: Animation } = {}
for name, id in ANIM_IDS do
	local a = Instance.new("Animation")
	a.Name = name
	a.AnimationId = id
	animations[name] = a
end

local root: Model? = nil
local t0 = 0
local film = workspace:GetAttribute("FilmScene") == true
local rootConns: { RBXScriptConnection } = {}

local fx = Instance.new("Folder")
fx.Name = "LifeFX"
fx.Parent = workspace

local function camPos(): Vector3
	local cam = workspace.CurrentCamera
	return if cam then cam.CFrame.Position else Vector3.zero
end

local function audioId(key: string): string?
	if not root then
		return nil
	end
	local v = root:GetAttribute("Audio_" .. key)
	if type(v) == "number" then
		return "rbxassetid://" .. tostring(v)
	elseif type(v) == "string" and v ~= "" then
		local list = string.split(v, ",")
		return "rbxassetid://" .. list[math.random(1, #list)]
	end
	return nil
end

local function playAt(key: string, pos: Vector3, volume: number, maxD: number)
	local id = audioId(key)
	if not id then
		return -- TODO id on the server: skipped
	end
	local att = Instance.new("Attachment")
	att.WorldPosition = pos
	att.Parent = workspace.Terrain
	local s = Instance.new("Sound")
	s.SoundId = id
	s.Volume = volume
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance = 12
	s.RollOffMaxDistance = maxD
	s.Parent = att
	s:Play()
	Debris:AddItem(att, 8)
end

local function play2D(key: string, volume: number)
	local id = audioId(key)
	if not id then
		return
	end
	local s = Instance.new("Sound")
	s.SoundId = id
	s.Volume = volume
	s.Parent = SoundService
	s:Play()
	Debris:AddItem(s, 8)
end

local function ghost(p: BasePart)
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
end

---------------------------------------------------------------------------
-- NPC animation
---------------------------------------------------------------------------

type Npc = {
	model: Model,
	hrp: BasePart,
	animator: Animator,
	scale: number,
	tracks: { [string]: AnimationTrack },
	base: string?,
	gestureTrack: AnimationTrack?,
	conn: RBXScriptConnection?,
	-- swing
	swingParts: { BasePart }?,
	swingOrig: { CFrame }?,
	swingRoot0: CFrame?,
}

local npcs: { [Model]: Npc } = {}

local function track(n: Npc, name: string): AnimationTrack?
	local t = n.tracks[name]
	if t then
		return t
	end
	local ok, res = pcall(function()
		return n.animator:LoadAnimation(animations[name])
	end)
	if not ok or not res then
		return nil
	end
	t = res :: AnimationTrack
	t.Priority = BASE_PRIORITY[name] or Enum.AnimationPriority.Action
	if BASE_PRIORITY[name] then
		t.Looped = true
	end
	n.tracks[name] = t
	return t
end

local function stopAll(n: Npc)
	for _, t in n.tracks do
		if t.IsPlaying then
			t:Stop(0.2)
		end
	end
	n.base = nil
end

local function playGesture(n: Npc)
	local name = n.model:GetAttribute("Gesture")
	if type(name) ~= "string" or not animations[name] then
		return
	end
	if (n.hrp.Position - camPos()).Magnitude > ANIM_RANGE then
		return
	end
	if n.base == "sit" and name ~= "wave" and name ~= "point" then
		name = "wave" -- seated people wave instead of jumping about
	end
	local t = track(n, name)
	if not t then
		return
	end
	if n.gestureTrack and n.gestureTrack.IsPlaying then
		n.gestureTrack:Stop(0.1)
	end
	n.gestureTrack = t
	t:Play(0.15)
	task.delay(2.4, function()
		if t.IsPlaying then
			t:Stop(0.3)
		end
	end)
end

local function addNpc(model: Model)
	if npcs[model] then
		return
	end
	task.spawn(function()
		local hum = model:WaitForChild("Humanoid", 10)
		local hrp = model:WaitForChild("HumanoidRootPart", 10)
		if not hum or not hrp or not model.Parent then
			return
		end
		local animator = hum:FindFirstChildOfClass("Animator") or hum:WaitForChild("Animator", 5)
		if not animator then
			return
		end
		local n: Npc = {
			model = model,
			hrp = hrp :: BasePart,
			animator = animator :: Animator,
			scale = (model:GetAttribute("Scale") or 1) :: number,
			tracks = {},
		}
		n.conn = model:GetAttributeChangedSignal("GestureN"):Connect(function()
			playGesture(n)
		end)
		npcs[model] = n
	end)
end

local function restoreSwing(n: Npc)
	if n.swingParts and n.swingOrig then
		for i, p in n.swingParts do
			p.CFrame = n.swingOrig[i]
		end
	end
	n.swingParts = nil
	n.swingOrig = nil
	n.swingRoot0 = nil
end

local function removeNpc(model: Model)
	local n = npcs[model]
	if not n then
		return
	end
	restoreSwing(n)
	if n.conn then
		n.conn:Disconnect()
	end
	pcall(stopAll, n)
	npcs[model] = nil
end

local function chooseBase(n: Npc): (string, number)
	local pose = n.model:GetAttribute("Pose")
	if pose == "sit" or pose == "swing" then
		return "sit", 1
	elseif pose == "dance" then
		return if #n.model.Name % 2 == 0 then "dance" else "dance2", 1
	elseif pose == "play" then
		return "dance2", 0.45
	end
	local v = n.hrp.AssemblyLinearVelocity
	local speed = Vector2.new(v.X, v.Z).Magnitude
	if speed > 0.6 and not n.hrp.Anchored then
		return "walk", math.clamp(speed / (14.5 * 0.75 * n.scale), 0.4, 1.4)
	end
	return "idle", 1
end

local function animateNpcs()
	local cam = camPos()
	for model, n in npcs do
		if not model.Parent or not n.hrp.Parent then
			removeNpc(model)
			continue
		end
		if (n.hrp.Position - cam).Magnitude > ANIM_RANGE then
			if n.base then
				stopAll(n)
			end
			continue
		end
		local want, speed = chooseBase(n)
		if want ~= n.base then
			if n.base and n.tracks[n.base] then
				n.tracks[n.base]:Stop(0.25)
			end
			local t = track(n, want)
			if t then
				t:Play(0.25)
			end
			n.base = want
		end
		local t = n.tracks[want]
		if t then
			t:AdjustSpeed(speed)
		end
	end
end

-- The swing kid: rock the kid, the seat and its two chains round the top bar.
local function swingNpcs(now: number)
	for _, n in npcs do
		local swinging = n.model:GetAttribute("Pose") == "swing"
		if not swinging then
			if n.swingParts then
				restoreSwing(n)
			end
			continue
		end
		local pivot = n.model:GetAttribute("SwingPivot")
		local link = n.model:FindFirstChild("SwingSeat")
		local seat = link and (link :: ObjectValue).Value
		if typeof(pivot) ~= "Vector3" or not seat or not seat:IsA("BasePart") then
			continue
		end
		if not n.swingParts then
			local parts: { BasePart } = { seat }
			local set = seat.Parent
			if set then
				for _, p in set:GetChildren() do
					if p:IsA("BasePart") and p.Name == "Chain" then
						local rel = seat.CFrame:PointToObjectSpace(p.Position)
						if math.abs(rel.X) < 1.4 then
							table.insert(parts, p)
						end
					end
				end
			end
			local orig = {}
			for i, p in parts do
				orig[i] = p.CFrame
			end
			n.swingParts = parts
			n.swingOrig = orig
			-- Same sitting frame the server uses (seat top + 1.5 studs, scaled).
			n.swingRoot0 = orig[1] * CFrame.new(0, seat.Size.Y / 2 + 1.5 * n.scale, 0)
		end
		local axis = seat.CFrame.RightVector
		local angle = math.rad(24) * math.sin(now * math.pi * 2 / 2.8)
		local rot = CFrame.new(pivot) * CFrame.fromAxisAngle(axis, angle) * CFrame.new(-pivot)
		for i, p in n.swingParts :: { BasePart } do
			p.CFrame = rot * (n.swingOrig :: { CFrame })[i]
		end
		n.hrp.CFrame = rot * (n.swingRoot0 :: CFrame)
	end
end

---------------------------------------------------------------------------
-- Ball between the two kids
---------------------------------------------------------------------------

local lastThrow = -1

local function moveBall(now: number)
	local r = root
	local props = r and r:FindFirstChild("Props")
	local ball = props and props:FindFirstChild("PlayBall") :: BasePart?
	if not ball then
		return
	end
	local a, b = ball:GetAttribute("A"), ball:GetAttribute("B")
	local period = ball:GetAttribute("Period") or 1.6
	if typeof(a) ~= "Vector3" or typeof(b) ~= "Vector3" then
		return
	end
	local cycle = now / period
	local leg = math.floor(cycle)
	local t = cycle - leg
	local from, to = a, b
	if leg % 2 == 1 then
		from, to = b, a
	end
	local pos = from:Lerp(to, t) + V(0, 4.5 * 4 * t * (1 - t), 0)
	local cf = CFrame.new(pos) * CFrame.Angles(0, 0, -t * math.pi * 2)
	local band = ball:FindFirstChild("BallBand") :: BasePart?
	if band then
		workspace:BulkMoveTo({ ball, band }, { cf, cf }, Enum.BulkMoveMode.FireCFrameChanged)
	else
		ball.CFrame = cf
	end
	if leg ~= lastThrow then
		lastThrow = leg
		local side = if leg % 2 == 0 then "A" else "B"
		for model, n in npcs do
			if model:GetAttribute("BallSide") == side and (n.hrp.Position - camPos()).Magnitude < ANIM_RANGE then
				local tr = track(n, "point")
				if tr then
					tr:Play(0.05)
					task.delay(0.5, function()
						tr:Stop(0.2)
					end)
				end
			end
		end
	end
end

---------------------------------------------------------------------------
-- Traffic
---------------------------------------------------------------------------

type Car = {
	model: Model,
	parts: { BasePart },
	offsets: { CFrame },
	radius: { number },
	cfs: { CFrame },
	s: number?,
	dist: number,
}

local cars: { [Model]: Car } = {}
local geo = { turn = 330, radius = 3, laneE = 83, laneW = 77, roadZ = 80, y = 0.12 }
local STRAIGHT, ARC, LOOP = 660, math.pi * 3, 1320 + 2 * math.pi * 3

local function readGeo(folder: Instance)
	for k in geo do
		local v = folder:GetAttribute(k)
		if type(v) == "number" then
			geo[k] = v
		end
	end
	STRAIGHT = geo.turn * 2
	ARC = math.pi * geo.radius
	LOOP = 2 * STRAIGHT + 2 * ARC
end

-- Same loop as the server's poseAt.
local function poseAt(s: number): CFrame
	local g = geo
	s = s % LOOP
	if s < STRAIGHT then
		local p = V(-g.turn + s, g.y, g.laneE)
		return CFrame.lookAt(p, p + V(1, 0, 0))
	end
	s -= STRAIGHT
	if s < ARC then
		local a = s / g.radius
		local p = V(g.turn + g.radius * math.sin(a), g.y, g.roadZ + g.radius * math.cos(a))
		return CFrame.lookAt(p, p + V(math.cos(a), 0, -math.sin(a)))
	end
	s -= ARC
	if s < STRAIGHT then
		local p = V(g.turn - s, g.y, g.laneW)
		return CFrame.lookAt(p, p + V(-1, 0, 0))
	end
	s -= STRAIGHT
	local a = s / g.radius
	local p = V(-g.turn - g.radius * math.sin(a), g.y, g.roadZ - g.radius * math.cos(a))
	return CFrame.lookAt(p, p + V(-math.cos(a), 0, math.sin(a)))
end

local function loopDelta(a: number, b: number): number
	local d = (a - b) % LOOP
	if d > LOOP / 2 then
		d -= LOOP
	end
	return d
end

local function tryAddCar(model: Model): boolean
	if cars[model] then
		return true
	end
	local rootPart = model.PrimaryPart
	local want = model:GetAttribute("Parts")
	if not rootPart then
		return false
	end
	local parts, offsets, radius, cfs = {}, {}, {}, {}
	local base = rootPart.CFrame
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(parts, d)
			table.insert(offsets, base:ToObjectSpace(d.CFrame))
			local spin = d:GetAttribute("Spin")
			table.insert(radius, if type(spin) == "number" and spin > 0 then spin else 0)
			table.insert(cfs, d.CFrame)
		end
	end
	if type(want) == "number" and #parts < want then
		return false -- still streaming in
	end
	cars[model] = { model = model, parts = parts, offsets = offsets, radius = radius, cfs = cfs, dist = 0 }
	return true
end

local function moveCars(dt: number)
	local r = root
	if not r then
		return
	end
	local nowRel = workspace:GetServerTimeNow() - t0
	for model, car in cars do
		if not model.Parent then
			cars[model] = nil
			continue
		end
		local st = model:GetAttribute("State")
		if typeof(st) ~= "Vector3" then
			continue
		end
		local elapsed = ((nowRel % 1000) - st.Z) % 1000
		if elapsed > 2 then
			elapsed = 2
		end
		local target = st.X + st.Y * elapsed
		local s = car.s
		if not s then
			s = target
		else
			local diff = loopDelta(target, s)
			if math.abs(diff) > 25 then
				s = target
			else
				s += st.Y * dt + diff * math.min(1, dt * 4)
			end
		end
		s = s % LOOP
		local moved = if car.s then math.abs(loopDelta(s, car.s)) else 0
		car.s = s
		car.dist += moved
		local base = poseAt(s)
		for i, off in car.offsets do
			local rad = car.radius[i]
			if rad > 0 then
				car.cfs[i] = base * off * CFrame.Angles(-car.dist / rad, 0, 0)
			else
				car.cfs[i] = base * off
			end
		end
		workspace:BulkMoveTo(car.parts, car.cfs, Enum.BulkMoveMode.FireCFrameChanged)
	end
end

---------------------------------------------------------------------------
-- Events
---------------------------------------------------------------------------

local FIRE_COLORS = {
	Color3.fromRGB(255, 90, 90),
	Color3.fromRGB(255, 210, 70),
	Color3.fromRGB(90, 170, 255),
	Color3.fromRGB(150, 230, 90),
	Color3.fromRGB(255, 150, 210),
	Color3.fromRGB(190, 140, 255),
}

local function burst(pos: Vector3, color: Color3)
	if film then
		return
	end
	local holder = Instance.new("Part")
	holder.Name = "Burst"
	holder.Size = V(1, 1, 1)
	holder.Transparency = 1
	ghost(holder)
	holder.CFrame = CFrame.new(pos)
	holder.Parent = fx
	local e = Instance.new("ParticleEmitter")
	e.Color = ColorSequence.new(color, Color3.new(1, 1, 1))
	e.LightEmission = 1
	e.Size = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 1.4),
		NumberSequenceKeypoint.new(1, 0),
	})
	e.Transparency = NumberSequence.new({
		NumberSequenceKeypoint.new(0, 0),
		NumberSequenceKeypoint.new(0.7, 0.2),
		NumberSequenceKeypoint.new(1, 1),
	})
	e.Lifetime = NumberRange.new(1.2, 1.9)
	e.Speed = NumberRange.new(20, 30)
	e.SpreadAngle = Vector2.new(180, 180)
	e.Drag = 2.5
	e.Acceleration = V(0, -8, 0)
	e.Rate = 0
	e.Parent = holder
	e:Emit(90)
	local light = Instance.new("PointLight")
	light.Color = color
	light.Range = 40
	light.Brightness = 3
	light.Parent = holder
	TweenService:Create(light, TweenInfo.new(0.8), { Brightness = 0 }):Play()
	playAt("pop", pos, 0.7, 400)
	Debris:AddItem(holder, 3)
end

local function rocket(from: Vector3, to: Vector3, color: Color3)
	if film then
		return
	end
	local p = Instance.new("Part")
	p.Name = "Rocket"
	p.Shape = Enum.PartType.Ball
	p.Size = V(0.7, 0.7, 0.7)
	p.Material = Enum.Material.Neon
	p.Color = color
	ghost(p)
	p.CFrame = CFrame.new(from)
	p.Parent = fx
	local a0 = Instance.new("Attachment")
	a0.Position = V(0, 0.3, 0)
	a0.Parent = p
	local a1 = Instance.new("Attachment")
	a1.Position = V(0, -0.3, 0)
	a1.Parent = p
	local trail = Instance.new("Trail")
	trail.Attachment0 = a0
	trail.Attachment1 = a1
	trail.Color = ColorSequence.new(color)
	trail.LightEmission = 1
	trail.Lifetime = 0.4
	trail.Parent = p
	playAt("whoosh", from, 0.4, 300)
	local tw = TweenService:Create(p, TweenInfo.new(0.9, Enum.EasingStyle.Quad, Enum.EasingDirection.Out), {
		CFrame = CFrame.new(to),
	})
	tw.Completed:Connect(function()
		p:Destroy()
		burst(to, color)
	end)
	tw:Play()
end

local function confetti(center: Vector3, width: number, seconds: number)
	local holder = Instance.new("Part")
	holder.Name = "Confetti"
	holder.Size = V(width, 0.2, 6)
	holder.Transparency = 1
	ghost(holder)
	holder.CFrame = CFrame.new(center)
	holder.Parent = fx
	local e = Instance.new("ParticleEmitter")
	e.Shape = Enum.ParticleEmitterShape.Box
	e.EmissionDirection = Enum.NormalId.Top
	e.Color = ColorSequence.new({
		ColorSequenceKeypoint.new(0, FIRE_COLORS[1]),
		ColorSequenceKeypoint.new(0.25, FIRE_COLORS[2]),
		ColorSequenceKeypoint.new(0.5, FIRE_COLORS[4]),
		ColorSequenceKeypoint.new(0.75, FIRE_COLORS[3]),
		ColorSequenceKeypoint.new(1, FIRE_COLORS[5]),
	})
	e.Size = NumberSequence.new(0.45)
	e.Squash = NumberSequence.new(0.6)
	e.Lifetime = NumberRange.new(4, 6)
	e.Rate = 70
	e.Speed = NumberRange.new(5, 10)
	e.SpreadAngle = Vector2.new(50, 50)
	e.Acceleration = V(0, -5, 0)
	e.Drag = 0.8
	e.Rotation = NumberRange.new(0, 360)
	e.RotSpeed = NumberRange.new(-220, 220)
	e.Parent = holder
	task.delay(seconds, function()
		e.Enabled = false
	end)
	Debris:AddItem(holder, seconds + 7)
end

local function fireworks()
	local screen = V(0, 40, -97)
	local r = root
	local world = workspace:FindFirstChild("Brightville")
	local panel = world and world:FindFirstChild("Panel", true)
	if panel and panel:IsA("BasePart") then
		screen = panel.Position
	end
	play2D("fanfare", 0.35)
	confetti(screen + V(0, 16, 3), 46, 6)
	task.spawn(function()
		for i = 1, 12 do
			if film or root ~= r then
				return
			end
			local x = screen.X + math.random(-22, 22)
			local from = V(x, screen.Y + 12, screen.Z + 2)
			local to = V(x + math.random(-4, 4), screen.Y + math.random(24, 36), screen.Z + math.random(0, 6))
			rocket(from, to, FIRE_COLORS[(i - 1) % #FIRE_COLORS + 1])
			task.wait(0.45 + math.random() * 0.5)
		end
	end)
end

local function balloonRelease()
	local r = root
	local people = r and r:FindFirstChild("People")
	local at = V(-14, 6, 46)
	if people then
		for _, m in people:GetChildren() do
			if m:GetAttribute("LifeRole") == "seller" and m:IsA("Model") then
				at = m:GetPivot().Position + V(0, 4, 0)
			end
		end
	end
	play2D("fanfare", 0.3)
	playAt("pop", at, 0.6, 200)
	local balloons = {}
	for i = 1, 16 do
		local b = Instance.new("Part")
		b.Name = "Balloon"
		b.Shape = Enum.PartType.Ball
		b.Size = V(1.6, 1.6, 1.6)
		b.Color = FIRE_COLORS[(i - 1) % #FIRE_COLORS + 1]
		b.Reflectance = 0.08
		ghost(b)
		local off = V(math.random(-30, 30) / 10, math.random(0, 20) / 10, math.random(-30, 30) / 10)
		b.CFrame = CFrame.new(at + off)
		b.Parent = fx
		table.insert(balloons, {
			part = b,
			start = at + off,
			rise = 3.5 + math.random() * 2.5,
			phase = math.random() * 6,
			delay = i * 0.12,
		})
	end
	local t = 0
	local conn
	conn = RunService.Heartbeat:Connect(function(dt)
		t += dt
		if film or t > 16 then
			conn:Disconnect()
			for _, b in balloons do
				b.part:Destroy()
			end
			return
		end
		for _, b in balloons do
			local lt = math.max(0, t - b.delay)
			local sway = V(math.sin(lt * 1.3 + b.phase) * 1.6, 0, math.cos(lt * 1.1 + b.phase) * 1.2)
			b.part.CFrame = CFrame.new(b.start + V(0, lt * b.rise, 0) + sway * math.min(1, lt))
			if t > 12 then
				b.part.Transparency = (t - 12) / 4
			end
		end
	end)
end

local function onEvent()
	local r = root
	if not r or film then
		return
	end
	local kind = r:GetAttribute("Event")
	if kind == "fireworks" then
		fireworks()
	elseif kind == "balloons" then
		balloonRelease()
	elseif kind == "parade" then
		play2D("fanfare", 0.3)
	end
	if kind ~= "" and kind ~= nil then
		play2D("cheer", 0.3) -- TODO id on the server: skipped until verified
	end
end

---------------------------------------------------------------------------
-- Birds: short chirps from the trees around you, now and then
---------------------------------------------------------------------------

task.spawn(function()
	while true do
		task.wait(3 + math.random() * 5)
		if root and not film then
			local cam = camPos()
			if cam.Y < 90 then
				local pos = cam + V(math.random(-35, 35), math.random(8, 18), math.random(-35, 35))
				playAt("birds", pos, 0.35, 90)
			end
		end
	end
end)

---------------------------------------------------------------------------
-- Finding the Life model (it disappears while filming)
---------------------------------------------------------------------------

local function detach()
	for _, c in rootConns do
		c:Disconnect()
	end
	table.clear(rootConns)
	for model in npcs do
		removeNpc(model)
	end
	table.clear(cars)
	root = nil
	fx:ClearAllChildren()
end

local function attach(r: Model)
	if root == r then
		return
	end
	detach()
	root = r
	t0 = (r:GetAttribute("T0") or 0) :: number
	local function watchPeople(folder: Instance)
		for _, m in folder:GetChildren() do
			if m:IsA("Model") then
				addNpc(m)
			end
		end
		table.insert(
			rootConns,
			folder.ChildAdded:Connect(function(m)
				if m:IsA("Model") then
					addNpc(m)
				end
			end)
		)
		table.insert(
			rootConns,
			folder.ChildRemoved:Connect(function(m)
				if m:IsA("Model") then
					removeNpc(m)
				end
			end)
		)
	end
	task.spawn(function()
		for _, name in { "People", "Parade" } do
			local f = r:WaitForChild(name, 15)
			if f and root == r then
				watchPeople(f)
			end
		end
		local traffic = r:WaitForChild("Traffic", 15)
		if traffic and root == r then
			readGeo(traffic)
		end
		local audio = r:WaitForChild("Audio", 15)
		if audio and root == r then
			for _, d in audio:GetDescendants() do
				if d:IsA("Sound") and d.Looped and not d.IsPlaying then
					d:Play()
				end
			end
		end
	end)
	table.insert(rootConns, r:GetAttributeChangedSignal("EventN"):Connect(onEvent))
end

workspace.ChildAdded:Connect(function(child)
	if child.Name == ROOT_NAME and child:IsA("Model") then
		attach(child)
	end
end)
workspace.ChildRemoved:Connect(function(child)
	if child == root then
		detach()
	end
end)
local existing = workspace:FindFirstChild(ROOT_NAME)
if existing and existing:IsA("Model") then
	attach(existing)
end

workspace:GetAttributeChangedSignal("FilmScene"):Connect(function()
	film = workspace:GetAttribute("FilmScene") == true
	if film then
		fx:ClearAllChildren()
	end
end)

---------------------------------------------------------------------------
-- Loops
---------------------------------------------------------------------------

local animClock = 0
RunService.Heartbeat:Connect(function(dt)
	local r = root
	if not r or film then
		return
	end
	local now = workspace:GetServerTimeNow()
	-- Vehicles that streamed in since last frame.
	local traffic = r:FindFirstChild("Traffic")
	if traffic then
		for _, m in traffic:GetChildren() do
			if m:IsA("Model") and not cars[m] then
				tryAddCar(m)
			end
		end
	end
	moveCars(dt)
	moveBall(now)
	swingNpcs(now)
	animClock += dt
	if animClock >= 0.1 then
		animClock = 0
		animateNpcs()
	end
end)
