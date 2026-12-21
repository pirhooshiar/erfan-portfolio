--[[
	engine.luau - a small fake Roblox engine for running Blokko Hero HQ's
	server build code headless in lune.

	What is real:   the Instance tree (lune's roblox library), CFrame/Vector3 maths,
	                attributes, and a spatial index so Workspace:Raycast /
	                Spherecast / GetPartBoundsInBox / GetPartBoundsInRadius return
	                sensible hits (box-shaped parts only, see LIMITS below).
	What is faked:  signals, tweens, task timing (sped up), Players (nobody joins),
	                CollectionService, PhysicsService, Debris, InsertService,
	                DataStores, animation tracks, Humanoid:MoveTo (teleports).

	LIMITS (honest): every part is treated as its oriented box (balls, cylinders
	and wedges included). Spherecast = raycast against boxes grown by the radius.
	No physics: unanchored parts never fall, nothing collides, nothing renders.
]]

local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local luau = require("@lune/luau")
local task = require("@lune/task")

local V = roblox.Vector3.new
local CF = roblox.CFrame

local Engine = {}

---------------------------------------------------------------------------
-- Log capture
---------------------------------------------------------------------------
Engine.log = {} :: { { level: string, step: string, text: string } }
Engine.currentStep = "load"
Engine.echo = false

local function record(level: string, ...)
	local parts = {}
	for i = 1, select("#", ...) do
		parts[i] = tostring((select(i, ...)))
	end
	local text = table.concat(parts, " ")
	table.insert(Engine.log, { level = level, step = Engine.currentStep, text = text })
	if Engine.echo then
		print(string.format("[%s:%s] %s", level, Engine.currentStep, text))
	end
end
Engine.record = record

---------------------------------------------------------------------------
-- Fake clock + task (time runs SPEED times faster than real time)
---------------------------------------------------------------------------
Engine.SPEED = 20
local realStart = os.clock()
local function fakeClock()
	return (os.clock() - realStart) * Engine.SPEED + 1000
end
Engine.clock = fakeClock

local function guard(label: string, fn, ...)
	if type(fn) ~= "function" then
		return fn, ...
	end
	local step = Engine.currentStep
	return function(...)
		local saved = Engine.currentStep
		Engine.currentStep = step
		local ok, err = xpcall(fn, function(e)
			local ok2, tb = pcall(debug.traceback, tostring(e), 2)
			return if ok2 then tb else tostring(e)
		end, ...)
		Engine.currentStep = saved
		if not ok then
			record("error", label .. ": " .. tostring(err))
		end
	end, ...
end

Engine.task = {
	spawn = function(f, ...)
		return task.spawn(guard("task.spawn", f, ...))
	end,
	defer = function(f, ...)
		return task.defer(guard("task.defer", f, ...))
	end,
	delay = function(t, f, ...)
		return task.delay((t or 0) / Engine.SPEED, guard("task.delay", f, ...))
	end,
	wait = function(t)
		task.wait((t or 0.03) / Engine.SPEED)
		return t or 0.03
	end,
	cancel = function(th)
		pcall(task.cancel, th)
	end,
	synchronize = function() end,
	desynchronize = function() end,
}

---------------------------------------------------------------------------
-- Signals
---------------------------------------------------------------------------
local function signal(name: string?)
	local s = { fns = {}, name = name }
	function s:Connect(fn)
		local entry = { fn = fn, live = true }
		table.insert(self.fns, entry)
		return {
			Connected = true,
			Disconnect = function()
				entry.live = false
			end,
		}
	end
	s.Once = s.Connect
	function s:Fire(...)
		for _, e in self.fns do
			if e.live then
				local f = guard("signal " .. tostring(self.name), e.fn)
				f(...)
			end
		end
	end
	function s:Wait()
		return nil
	end
	return s
end
Engine.signal = signal

local attrSignals = setmetatable({}, { __mode = "k" })
local function attrSignal(inst, name)
	attrSignals[inst] = attrSignals[inst] or {}
	attrSignals[inst][name] = attrSignals[inst][name] or signal("attr " .. name)
	return attrSignals[inst][name]
end
Engine.attrSignal = attrSignal

---------------------------------------------------------------------------
-- Geometry helpers
---------------------------------------------------------------------------
-- World axis-aligned bounds of an oriented box.
local function aabbOf(cf, size)
	local p = cf.Position
	local r, u, l = cf.RightVector, cf.UpVector, cf.LookVector
	local hx = 0.5 * (math.abs(r.X) * size.X + math.abs(u.X) * size.Y + math.abs(l.X) * size.Z)
	local hy = 0.5 * (math.abs(r.Y) * size.X + math.abs(u.Y) * size.Y + math.abs(l.Y) * size.Z)
	local hz = 0.5 * (math.abs(r.Z) * size.X + math.abs(u.Z) * size.Y + math.abs(l.Z) * size.Z)
	return p.X - hx, p.Y - hy, p.Z - hz, p.X + hx, p.Y + hy, p.Z + hz
end
Engine.aabbOf = aabbOf

---------------------------------------------------------------------------
-- Spatial index over BaseParts that are descendants of Workspace.
-- Rebuilt on demand (Engine.invalidate()), and automatically before each
-- build step by the runner.
---------------------------------------------------------------------------
local CELL = 16
local index = nil :: any
local dirty = true

function Engine.invalidate()
	dirty = true
end

local function safeGet(inst, prop, default)
	local ok, v = pcall(function()
		return inst[prop]
	end)
	if ok and v ~= nil then
		return v
	end
	return default
end
Engine.safeGet = safeGet

-- Records: { part, cf, size, minX..maxZ, collide, query, transparency, group }
function Engine.partRecord(part)
	local cf = part.CFrame
	local size = part.Size
	local x0, y0, z0, x1, y1, z1 = aabbOf(cf, size)
	return {
		part = part,
		cf = cf,
		size = size,
		x0 = x0,
		y0 = y0,
		z0 = z0,
		x1 = x1,
		y1 = y1,
		z1 = z1,
		collide = safeGet(part, "CanCollide", true),
		query = safeGet(part, "CanQuery", true),
		transparency = safeGet(part, "Transparency", 0),
		group = safeGet(part, "CollisionGroup", "Default"),
		shape = if part.ClassName == "Part" or part.ClassName == "SpawnLocation" then tostring(safeGet(part, "Shape", "Block")) else "Block",
	}
end

local workspaceRef = nil

local function rebuild()
	local recs = {}
	local cells = {}
	for _, d in workspaceRef:GetDescendants() do
		if d:IsA("BasePart") then
			local rec = Engine.partRecord(d)
			table.insert(recs, rec)
			local cx0, cx1 = math.floor(rec.x0 / CELL), math.floor(rec.x1 / CELL)
			local cz0, cz1 = math.floor(rec.z0 / CELL), math.floor(rec.z1 / CELL)
			for cx = cx0, cx1 do
				for cz = cz0, cz1 do
					local key = cx * 100003 + cz
					local list = cells[key]
					if not list then
						list = {}
						cells[key] = list
					end
					table.insert(list, rec)
				end
			end
		end
	end
	index = { recs = recs, cells = cells }
	dirty = false
end

local function getIndex()
	if dirty or not index then
		rebuild()
	end
	return index
end
Engine.getIndex = getIndex

-- Candidate records whose cells touch the XZ rectangle.
local function candidates(x0, z0, x1, z1)
	local idx = getIndex()
	local seen = {}
	local out = {}
	for cx = math.floor(x0 / CELL), math.floor(x1 / CELL) do
		for cz = math.floor(z0 / CELL), math.floor(z1 / CELL) do
			local list = idx.cells[cx * 100003 + cz]
			if list then
				for _, rec in list do
					if not seen[rec] then
						seen[rec] = true
						table.insert(out, rec)
					end
				end
			end
		end
	end
	return out
end
Engine.candidates = candidates

-- Filter from RaycastParams / OverlapParams (our fake tables).
local function makeFilter(params)
	params = params or {}
	local list = params.FilterDescendantsInstances or {}
	local set = {}
	for _, inst in list do
		set[inst] = true
	end
	local include = params.FilterType == roblox.Enum.RaycastFilterType.Include
		or tostring(params.FilterType) == "Enum.RaycastFilterType.Include"
		or tostring(params.FilterType) == "Enum.RaycastFilterType.Whitelist"
	local respectCollide = params.RespectCanCollide == true
	local cache = {}
	return function(rec)
		local part = rec.part
		if part.Parent == nil then
			return false
		end
		if respectCollide and not rec.collide then
			return false
		end
		local c = cache[part]
		if c ~= nil then
			return c
		end
		local inList = false
		local node = part
		while node do
			if set[node] then
				inList = true
				break
			end
			node = node.Parent
		end
		local ok = if include then inList else not inList
		cache[part] = ok
		return ok
	end
end

-- Ray vs oriented box (grown by `grow`). Returns t (0..1 along dir) and world normal.
local function rayBox(rec, origin, dir, grow)
	local cf = rec.cf
	local o = cf:PointToObjectSpace(origin)
	local d = cf:VectorToObjectSpace(dir)
	local h = { rec.size.X / 2 + grow, rec.size.Y / 2 + grow, rec.size.Z / 2 + grow }
	local oo = { o.X, o.Y, o.Z }
	local dd = { d.X, d.Y, d.Z }
	local tmin, tmax = -math.huge, math.huge
	local axis, sign = 0, 0
	for i = 1, 3 do
		if math.abs(dd[i]) < 1e-9 then
			if oo[i] < -h[i] or oo[i] > h[i] then
				return nil
			end
		else
			local t1 = (-h[i] - oo[i]) / dd[i]
			local t2 = (h[i] - oo[i]) / dd[i]
			local s = -1
			if t1 > t2 then
				t1, t2 = t2, t1
				s = 1
			end
			if t1 > tmin then
				tmin = t1
				axis = i
				sign = s
			end
			if t2 < tmax then
				tmax = t2
			end
			if tmin > tmax then
				return nil
			end
		end
	end
	if tmax < 0 or tmin > 1 then
		return nil
	end
	if tmin < 0 then
		-- Origin inside the box: Roblox ignores parts the ray starts inside.
		return nil
	end
	local n = if axis == 1 then V(sign, 0, 0) elseif axis == 2 then V(0, sign, 0) else V(0, 0, sign)
	return tmin, cf:VectorToWorldSpace(n)
end

local function cast(origin, dir, params, grow)
	local ex = origin + dir
	local x0, x1 = math.min(origin.X, ex.X) - grow, math.max(origin.X, ex.X) + grow
	local z0, z1 = math.min(origin.Z, ex.Z) - grow, math.max(origin.Z, ex.Z) + grow
	local y0, y1 = math.min(origin.Y, ex.Y) - grow, math.max(origin.Y, ex.Y) + grow
	local accept = makeFilter(params)
	local best, bestN, bestRec = math.huge, nil, nil
	for _, rec in candidates(x0, z0, x1, z1) do
		if rec.query and rec.x1 >= x0 and rec.x0 <= x1 and rec.y1 >= y0 and rec.y0 <= y1 and rec.z1 >= z0 and rec.z0 <= z1 then
			if accept(rec) then
				local t, n = rayBox(rec, origin, dir, grow)
				if t and t < best then
					best, bestN, bestRec = t, n, rec
				end
			end
		end
	end
	if not bestRec then
		return nil
	end
	local pos = origin + dir * best
	return {
		Instance = bestRec.part,
		Position = pos,
		Normal = bestN,
		Distance = dir.Magnitude * best,
		Material = safeGet(bestRec.part, "Material", roblox.Enum.Material.Plastic),
	}
end
Engine.raycast = function(origin, dir, params)
	return cast(origin, dir, params, 0)
end

local function boxQuery(cf, size, params)
	local x0, y0, z0, x1, y1, z1 = aabbOf(cf, size)
	local accept = makeFilter(params)
	local out = {}
	for _, rec in candidates(x0, z0, x1, z1) do
		if rec.query and rec.x1 > x0 and rec.x0 < x1 and rec.y1 > y0 and rec.y0 < y1 and rec.z1 > z0 and rec.z0 < z1 then
			if accept(rec) then
				table.insert(out, rec.part)
			end
		end
	end
	return out
end

---------------------------------------------------------------------------
-- Source rewriting (lune can't read some non-serialized properties)
---------------------------------------------------------------------------
local function rewrite(src: string): string
	src = string.gsub(src, 'game:GetService%("(%w+)"%)', '__svc("%1")')
	-- `pre` swallows a preceding ")", "]", "." or ":" so chains like
	-- `(x :: BasePart).CFrame.Position` are left alone (CFrame.Position works natively).
	src = string.gsub(src, "([%.%):%]]?)([%a_][%w_%.]*)%.Position%f[^%w_](%s*)(=?)(=?)", function(pre, chain, ws, e1, e2)
		if pre ~= "" or (e1 == "=" and e2 ~= "=") then
			return nil
		end
		return "__pos(" .. chain .. ")" .. ws .. e1 .. e2
	end)
	-- Reads only; assignments (`x.Prop = v`) are left alone (setters are stubbed).
	local function readOnly(prop: string, fnName: string)
		src = string.gsub(src, "([%.%):%]]?)([%a_][%w_%.]*)%." .. prop .. "%f[^%w_](%s*)(=?)(=?)", function(pre, chain, ws, e1, e2)
			if pre ~= "" or (e1 == "=" and e2 ~= "=") then
				return nil
			end
			return fnName .. "(" .. chain .. ")" .. ws .. e1 .. e2
		end)
	end
	readOnly("Occupant", "__nil")
	readOnly("AssemblyLinearVelocity", "__vel")
	readOnly("AssemblyAngularVelocity", "__vel")
	src = string.gsub(src, "([%a_][%w_%.]*)%.WorldPosition = ", "__nil(%1) ; local _wp = ")
	return src
end
Engine.rewrite = rewrite

---------------------------------------------------------------------------
-- Install: patch lune's Instance classes and build the script environment.
---------------------------------------------------------------------------
function Engine.install(game)
	local workspace = game:GetService("Workspace")
	workspaceRef = workspace
	local impl = function(cls, name, fn)
		pcall(roblox.implementMethod, cls, name, fn)
	end
	local implP = function(cls, name, get, set)
		pcall(roblox.implementProperty, cls, name, get, set)
	end

	local allClasses = {
		"Workspace", "Model", "Part", "Folder", "Lighting", "Instance", "BasePart", "Seat", "MeshPart",
		"WedgePart", "CornerWedgePart", "TrussPart", "SpawnLocation", "Humanoid", "Attachment",
		"ServerStorage", "ReplicatedStorage", "ModuleScript", "Tool", "VehicleSeat", "UnionOperation",
		"ProximityPrompt", "ClickDetector", "Sound", "BillboardGui", "SurfaceGui", "ParticleEmitter",
		"PointLight", "SpotLight", "SurfaceLight", "Beam", "Trail", "Decal", "Texture", "Accessory",
		"StringValue", "NumberValue", "IntValue", "BoolValue", "ObjectValue", "CFrameValue", "Vector3Value",
		"RemoteEvent", "RemoteFunction", "BindableEvent", "Animator", "AnimationController", "Weld",
		"WeldConstraint", "Motor6D", "Highlight", "TextLabel", "Frame", "ImageLabel", "Configuration",
	}
	for _, cls in allClasses do
		impl(cls, "GetAttributeChangedSignal", function(self, name)
			return attrSignal(self, name)
		end)
		impl(cls, "GetPropertyChangedSignal", function()
			return signal("prop")
		end)
		implP(cls, "ChildAdded", function()
			return signal("ChildAdded")
		end, function() end)
		implP(cls, "ChildRemoved", function()
			return signal("ChildRemoved")
		end, function() end)
		implP(cls, "DescendantAdded", function()
			return signal("DescendantAdded")
		end, function() end)
		implP(cls, "DescendantRemoving", function()
			return signal("DescendantRemoving")
		end, function() end)
		implP(cls, "AncestryChanged", function()
			return signal("AncestryChanged")
		end, function() end)
		implP(cls, "Changed", function()
			return signal("Changed")
		end, function() end)
		implP(cls, "Destroying", function()
			return signal("Destroying")
		end, function() end)
		impl(cls, "WaitForChild", function(self, name)
			return self:FindFirstChild(name)
		end)
	end

	-- BaseParts: Position / Orientation are not serialized, so lune lacks them.
	local partClasses = { "Part", "Seat", "WedgePart", "SpawnLocation", "MeshPart", "TrussPart", "CornerWedgePart", "BasePart", "VehicleSeat", "UnionOperation" }
	for _, cls in partClasses do
		implP(cls, "Position", function(self)
			return self.CFrame.Position
		end, function(self, v)
			self.CFrame = CF.new(v) * self.CFrame.Rotation
		end)
		implP(cls, "Orientation", function(self)
			local x, y, z = self.CFrame:ToOrientation()
			return V(math.deg(x), math.deg(y), math.deg(z))
		end, function(self, v)
			self.CFrame = CF.new(self.CFrame.Position) * CF.fromOrientation(math.rad(v.X), math.rad(v.Y), math.rad(v.Z))
		end)
		impl(cls, "SetNetworkOwner", function() end)
		impl(cls, "SetNetworkOwnershipAuto", function() end)
		impl(cls, "GetMass", function(self)
			local s = self.Size
			return s.X * s.Y * s.Z * 0.7
		end)
		impl(cls, "ApplyImpulse", function() end)
		impl(cls, "GetPivot", function(self)
			return self.CFrame
		end)
		impl(cls, "PivotTo", function(self, cf)
			self.CFrame = cf
		end)
		implP(cls, "AssemblyLinearVelocity", function()
			return V(0, 0, 0)
		end, function() end)
		implP(cls, "AssemblyAngularVelocity", function()
			return V(0, 0, 0)
		end, function() end)
		implP(cls, "Touched", function()
			return signal("Touched")
		end, function() end)
		implP(cls, "TouchEnded", function()
			return signal("TouchEnded")
		end, function() end)
		impl(cls, "GetTouchingParts", function()
			return {}
		end)
	end
	implP("Seat", "Occupant", function()
		return nil
	end, function() end)
	implP("Seat", "Sit", function() end, function() end)

	-- Model bounds / pivot.
	local function bbox(self)
		local x0, y0, z0, x1, y1, z1 = math.huge, math.huge, math.huge, -math.huge, -math.huge, -math.huge
		local n = 0
		for _, d in self:GetDescendants() do
			if d:IsA("BasePart") then
				local a, b, c, e, f, g = aabbOf(d.CFrame, d.Size)
				x0, y0, z0 = math.min(x0, a), math.min(y0, b), math.min(z0, c)
				x1, y1, z1 = math.max(x1, e), math.max(y1, f), math.max(z1, g)
				n += 1
			end
		end
		if n == 0 then
			return CF.new(), V(0, 0, 0)
		end
		return CF.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), V(x1 - x0, y1 - y0, z1 - z0)
	end
	Engine.modelBounds = bbox
	local pivots = setmetatable({}, { __mode = "k" })
	impl("Model", "GetBoundingBox", bbox)
	impl("Model", "GetExtentsSize", function(self)
		local _, s = bbox(self)
		return s
	end)
	local function getPivot(self)
		local pp = safeGet(self, "PrimaryPart", nil)
		if pp then
			return pp.CFrame
		end
		if pivots[self] then
			return pivots[self]
		end
		return (bbox(self))
	end
	impl("Model", "GetPivot", getPivot)
	implP("Model", "WorldPivot", getPivot, function(self, cf)
		pivots[self] = cf
	end)
	impl("Model", "PivotTo", function(self, cf)
		local pivot = getPivot(self)
		for _, d in self:GetDescendants() do
			if d:IsA("BasePart") then
				d.CFrame = cf * pivot:ToObjectSpace(d.CFrame)
			end
		end
		if pivots[self] then
			pivots[self] = cf
		end
	end)
	impl("Model", "SetPrimaryPartCFrame", function(self, cf)
		local pp = self.PrimaryPart
		if pp then
			local base = pp.CFrame
			for _, d in self:GetDescendants() do
				if d:IsA("BasePart") then
					d.CFrame = cf * base:ToObjectSpace(d.CFrame)
				end
			end
		end
	end)
	local scales = setmetatable({}, { __mode = "k" })
	impl("Model", "GetScale", function(self)
		return scales[self] or 1
	end)
	impl("Model", "ScaleTo", function(self, s)
		local old = scales[self] or 1
		local k = s / old
		local pivot = getPivot(self)
		for _, d in self:GetDescendants() do
			if d:IsA("BasePart") then
				local rel = pivot:ToObjectSpace(d.CFrame)
				d.Size = d.Size * k
				d.CFrame = pivot * (CF.new(rel.Position * k) * rel.Rotation)
			end
		end
		scales[self] = s
	end)

	-- Humanoids: MoveTo teleports (logic coverage, not physics).
	impl("Humanoid", "MoveTo", function(self, target)
		local root = self.Parent and self.Parent:FindFirstChild("HumanoidRootPart")
		if root and not root.Anchored then
			root.CFrame = CF.new(V(target.X, root.CFrame.Position.Y, target.Z)) * root.CFrame.Rotation
		end
	end)
	impl("Humanoid", "SetStateEnabled", function() end)
	impl("Humanoid", "ChangeState", function() end)
	impl("Humanoid", "GetState", function()
		return roblox.Enum.HumanoidStateType.Running
	end)
	impl("Humanoid", "ApplyDescription", function() end)
	implP("Humanoid", "MoveToFinished", function()
		return signal("MoveToFinished")
	end, function() end)
	implP("Humanoid", "Died", function()
		return signal("Died")
	end, function() end)
	implP("Humanoid", "Seated", function()
		return signal("Seated")
	end, function() end)
	implP("Humanoid", "SeatPart", function()
		return nil
	end, function() end)
	local function fakeTrack(anim)
		local t = { IsPlaying = false, Looped = false, Name = anim and anim.Name or "?", Length = 1, TimePosition = 0, Speed = 1 }
		function t:Play()
			self.IsPlaying = true
		end
		function t:Stop()
			self.IsPlaying = false
		end
		function t:AdjustSpeed() end
		function t:AdjustWeight() end
		t.Stopped = signal("Stopped")
		t.Ended = signal("Ended")
		function t:GetMarkerReachedSignal()
			return signal("marker")
		end
		return t
	end
	impl("Animator", "LoadAnimation", function(_, anim)
		return fakeTrack(anim)
	end)
	impl("Humanoid", "LoadAnimation", function(_, anim)
		return fakeTrack(anim)
	end)
	impl("Sound", "Play", function() end)
	impl("Sound", "Stop", function() end)
	impl("Sound", "Pause", function() end)
	impl("Sound", "Resume", function() end)
	impl("ParticleEmitter", "Emit", function() end)
	implP("ProximityPrompt", "Triggered", function()
		return signal("Triggered")
	end, function() end)
	implP("ClickDetector", "MouseClick", function()
		return signal("MouseClick")
	end, function() end)
	implP("RemoteEvent", "OnServerEvent", function()
		return signal("OnServerEvent")
	end, function() end)
	impl("RemoteEvent", "FireClient", function() end)
	impl("RemoteEvent", "FireAllClients", function() end)
	implP("RemoteFunction", "OnServerInvoke", function()
		return nil
	end, function() end)
	implP("BindableEvent", "Event", function()
		return signal("Event")
	end, function() end)
	impl("BindableEvent", "Fire", function() end)

	-- Terrain: fills are recorded, not modelled (terrain water / grass is invisible to the checks).
	Engine.terrainCalls = 0
	for _, m in { "FillBlock", "FillBall", "FillCylinder", "FillWedge", "FillRegion", "Clear", "ReplaceMaterial", "WriteVoxels" } do
		impl("Terrain", m, function()
			Engine.terrainCalls += 1
		end)
	end
	impl("Terrain", "ReadVoxels", function()
		return {}, {}
	end)

	-- Workspace queries.
	impl("Workspace", "Raycast", function(_, origin, dir, params)
		return cast(origin, dir, params, 0)
	end)
	impl("Workspace", "Spherecast", function(_, origin, radius, dir, params)
		return cast(origin, dir, params, radius)
	end)
	impl("Workspace", "Blockcast", function(_, cf, size, dir, params)
		return cast(cf.Position, dir, params, math.max(size.X, size.Y, size.Z) / 2)
	end)
	impl("Workspace", "GetPartBoundsInBox", function(_, cf, size, params)
		return boxQuery(cf, size, params)
	end)
	impl("Workspace", "GetPartBoundsInRadius", function(_, pos, r, params)
		return boxQuery(CF.new(pos), V(2 * r, 2 * r, 2 * r), params)
	end)
	impl("Workspace", "GetPartsInPart", function(_, part, params)
		return boxQuery(part.CFrame, part.Size, params)
	end)
	impl("Workspace", "GetServerTimeNow", function()
		return fakeClock() + 1.7e9
	end)
	impl("Workspace", "BulkMoveTo", function(_, parts, cfs)
		for i, p in parts do
			p.CFrame = cfs[i]
		end
	end)
	impl("Workspace", "GetRealPhysicsFPS", function()
		return 60
	end)

	-----------------------------------------------------------------------
	-- Fake services
	-----------------------------------------------------------------------
	local tags = setmetatable({}, { __mode = "k" })
	local CollectionService = {}
	function CollectionService:AddTag(inst, tag)
		tags[inst] = tags[inst] or {}
		tags[inst][tag] = true
	end
	function CollectionService:RemoveTag(inst, tag)
		if tags[inst] then
			tags[inst][tag] = nil
		end
	end
	function CollectionService:HasTag(inst, tag)
		return tags[inst] ~= nil and tags[inst][tag] == true
	end
	function CollectionService:GetTags(inst)
		local out = {}
		for t in tags[inst] or {} do
			table.insert(out, t)
		end
		return out
	end
	function CollectionService:GetTagged(tag)
		local out = {}
		for inst, set in tags do
			if set[tag] then
				table.insert(out, inst)
			end
		end
		return out
	end
	function CollectionService:GetInstanceAddedSignal()
		return signal("tagAdded")
	end
	function CollectionService:GetInstanceRemovedSignal()
		return signal("tagRemoved")
	end
	Engine.tags = tags

	local Players = {
		PlayerAdded = signal("PlayerAdded"),
		PlayerRemoving = signal("PlayerRemoving"),
		LocalPlayer = nil,
		MaxPlayers = 20,
	}
	function Players:GetPlayers()
		return {}
	end
	function Players:GetPlayerFromCharacter()
		return nil
	end
	function Players:GetUserIdFromNameAsync()
		return 1
	end

	local groups = { Default = true }
	local PhysicsService = {}
	function PhysicsService:IsCollisionGroupRegistered(n)
		return groups[n] == true
	end
	function PhysicsService:RegisterCollisionGroup(n)
		groups[n] = true
	end
	function PhysicsService:CollisionGroupSetCollidable(a, b)
		if not (groups[a] and groups[b]) then
			error("collision group not registered: " .. tostring(a) .. "/" .. tostring(b))
		end
	end
	function PhysicsService:CollisionGroupsAreCollidable()
		return true
	end
	function PhysicsService:GetRegisteredCollisionGroups()
		return {}
	end

	Engine.tweens = 0
	local TweenService = {}
	function TweenService:Create(inst, info, goal)
		local tw = { Completed = signal("TweenCompleted"), PlaybackState = nil }
		function tw:Play()
			Engine.tweens += 1
			-- Apply the goal at once, so positions end up where they would.
			for k, v in goal or {} do
				pcall(function()
					inst[k] = v
				end)
			end
			local c = self.Completed
			Engine.task.defer(function()
				c:Fire(roblox.Enum.PlaybackState.Completed)
			end)
		end
		function tw:Cancel() end
		function tw:Pause() end
		function tw:Destroy() end
		return tw
	end
	function TweenService:GetValue(alpha)
		return alpha
	end

	local heartbeat = signal("Heartbeat")
	Engine.heartbeat = heartbeat
	local RunService = {
		Heartbeat = heartbeat,
		Stepped = heartbeat,
		PreSimulation = heartbeat,
		PostSimulation = heartbeat,
		RenderStepped = heartbeat,
	}
	function RunService:IsServer()
		return true
	end
	function RunService:IsClient()
		return false
	end
	function RunService:IsStudio()
		return false
	end
	function RunService:IsRunning()
		return true
	end
	function RunService:BindToRenderStep() end

	local Debris = {}
	function Debris:AddItem() end

	local InsertService = {}
	function InsertService:LoadAsset(id)
		error("InsertService:LoadAsset(" .. tostring(id) .. ") not available headless")
	end

	local function fakeStore()
		local data = {}
		local st = {}
		function st:GetAsync(k)
			return data[k]
		end
		function st:SetAsync(k, v)
			data[k] = v
		end
		function st:UpdateAsync(k, f)
			data[k] = f(data[k])
			return data[k]
		end
		function st:RemoveAsync(k)
			data[k] = nil
		end
		return st
	end
	local DataStoreService = {}
	function DataStoreService:GetDataStore()
		return fakeStore()
	end
	function DataStoreService:GetOrderedDataStore()
		return fakeStore()
	end

	local fakeServices = {
		CollectionService = CollectionService,
		Players = Players,
		PhysicsService = PhysicsService,
		TweenService = TweenService,
		RunService = RunService,
		Debris = Debris,
		InsertService = InsertService,
		DataStoreService = DataStoreService,
		MarketplaceService = {
			PromptProductPurchase = function() end,
			PromptGamePassPurchase = function() end,
			UserOwnsGamePassAsync = function()
				return false
			end,
		},
		HttpService = {
			JSONEncode = function(_, v)
				return tostring(v)
			end,
			GenerateGUID = function()
				return "00000000-0000-0000-0000-000000000000"
			end,
		},
		MessagingService = { SubscribeAsync = function() end, PublishAsync = function() end },
		TextService = {},
		BadgeService = { AwardBadge = function() end },
	}
	local function svc(name)
		if fakeServices[name] then
			return fakeServices[name]
		end
		return game:GetService(name)
	end
	Engine.services = fakeServices

	-- Lighting signals used by Decor/DayNight.
	impl("Lighting", "GetMinutesAfterMidnight", function(self)
		return (safeGet(self, "ClockTime", 14) or 14) * 60
	end)
	impl("Lighting", "SetMinutesAfterMidnight", function(self, m)
		self.ClockTime = (m / 60) % 24
	end)

	-----------------------------------------------------------------------
	-- Globals the scripts expect
	-----------------------------------------------------------------------
	local RaycastParams = {
		new = function()
			return { FilterDescendantsInstances = {}, FilterType = roblox.Enum.RaycastFilterType.Exclude, RespectCanCollide = false }
		end,
	}
	local OverlapParams = {
		new = function()
			return { FilterDescendantsInstances = {}, FilterType = roblox.Enum.RaycastFilterType.Exclude, RespectCanCollide = false, MaxParts = 0 }
		end,
	}
	local TweenInfo = {
		new = function(t, ...)
			return { Time = t or 1, ... }
		end,
	}
	local Random = {}
	Random.__index = Random
	function Random.new(seed)
		return setmetatable({ s = math.max(1, math.floor(math.abs(seed or 1)) % 2147483647) }, Random)
	end
	function Random:_next()
		self.s = (self.s * 16807) % 2147483647
		return self.s / 2147483647
	end
	function Random:NextNumber(a, b)
		a = a or 0
		b = b or 1
		return a + (b - a) * self:_next()
	end
	function Random:NextInteger(a, b)
		return math.min(b, math.floor(a + (b - a + 1) * self:_next()))
	end
	function Random:NextUnitVector()
		local v = V(self:NextNumber(-1, 1), self:NextNumber(-1, 1), self:NextNumber(-1, 1))
		return if v.Magnitude > 0 then v.Unit else V(0, 1, 0)
	end
	function Random:Shuffle(t)
		for i = #t, 2, -1 do
			local j = self:NextInteger(1, i)
			t[i], t[j] = t[j], t[i]
		end
	end
	function Random:Clone()
		return setmetatable({ s = self.s }, Random)
	end

	local fakeOs = setmetatable({ clock = fakeClock }, { __index = os })
	local cache = {}
	Engine.moduleCache = cache

	local function makeEnv(scriptInst)
		local env = {
			script = scriptInst,
			game = game,
			workspace = workspace,
			Workspace = workspace,
			task = Engine.task,
			wait = Engine.task.wait,
			delay = Engine.task.delay,
			spawn = Engine.task.spawn,
			tick = fakeClock,
			time = fakeClock,
			os = fakeOs,
			RaycastParams = RaycastParams,
			OverlapParams = OverlapParams,
			Random = Random,
			TweenInfo = TweenInfo,
			typeof = typeof,
			print = function(...)
				record("print", ...)
			end,
			warn = function(...)
				record("warn", ...)
			end,
			__svc = svc,
			__pos = function(x)
				if typeof(x) == "Instance" and x:IsA("BasePart") then
					return x.CFrame.Position
				end
				return x.Position
			end,
			__nil = function()
				return nil
			end,
			__vel = function()
				return V(0, 0, 0)
			end,
		}
		for k, v in roblox do
			if type(k) == "string" and string.match(k, "^%u") and env[k] == nil then
				env[k] = v
			end
		end
		env.require = function(m)
			if typeof(m) ~= "Instance" then
				error("require of non-instance: " .. tostring(m))
			end
			if cache[m] ~= nil then
				return cache[m]
			end
			local src = rewrite(m.Source)
			local fn = luau.load(src, { debugName = m:GetFullName(), environment = makeEnv(m) })
			local res = fn()
			cache[m] = res
			return res
		end
		return env
	end
	Engine.makeEnv = makeEnv
	Engine.require = makeEnv(nil).require
	return Engine
end

-- Load a place file.
function Engine.loadPlace(path: string)
	return roblox.deserializePlace(fs.readFile(path))
end

return Engine
