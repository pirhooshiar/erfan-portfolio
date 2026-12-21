--[[
	HeroPark (client)
	-----------------
	Smooth, client-side life for Hero Park (built by src/server/world/HeroPark.luau):
	  * models with an HPMotion attribute move every frame, on the server clock
	    so every player sees the same thing:
	        spin  - turn about Center at Speed rad/s (merry-go-round, spinning
	                bar, boats, stars), optional Bob (studs)
	        slide - move along Axis and back over Period (moving platforms)
	        swing - rock about Pivot's X axis by Amp radians (swings)
	        bob   - float up and down by Amp studs (balloons, spring riders)
	    Moving floors also get their velocity set, so you ride along on them.
	  * jump pads (HPLaunch), the zipline and the telescope prompts,
	  * the splash pad's jets taking turns,
	  * little messages from the server (checkpoints, course time, chest).
]]

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer
local root = workspace:WaitForChild("HeroPark", 60)
if not root then
	warn("[HeroPark] park not found; skipping park effects.")
	return
end

local TAU = 2 * math.pi

---------------------------------------------------------------------------
-- Motion
---------------------------------------------------------------------------

type Mover = {
	kind: string,
	parts: { BasePart },
	offsets: { CFrame },
	center: Vector3,
	pivot: CFrame,
	speed: number,
	axis: Vector3,
	amp: number,
	period: number,
	phase: number,
	bob: number,
}

local movers: { Mover } = {}

local function num(m: Instance, name: string, default: number): number
	local v = m:GetAttribute(name)
	return if type(v) == "number" then v else default
end

local function addMover(m: Model)
	local kind = m:GetAttribute("HPMotion")
	if type(kind) ~= "string" then
		return
	end
	local parts: { BasePart } = {}
	for _, d in m:GetDescendants() do
		if d:IsA("BasePart") then
			table.insert(parts, d)
		end
	end
	if #parts == 0 then
		return
	end
	local center = m:GetAttribute("Center")
	local pivot = m:GetAttribute("Pivot")
	local axis = m:GetAttribute("Axis")
	local mv: Mover = {
		kind = kind,
		parts = parts,
		offsets = {},
		center = if typeof(center) == "Vector3" then center else parts[1].Position,
		pivot = if typeof(pivot) == "CFrame" then pivot else parts[1].CFrame,
		speed = num(m, "Speed", 1),
		axis = if typeof(axis) == "Vector3" then axis else Vector3.zero,
		amp = num(m, "Amp", 0),
		period = math.max(num(m, "Period", 3), 0.1),
		phase = num(m, "Phase", 0),
		bob = num(m, "Bob", 0),
	}
	local base = if kind == "spin" then CFrame.new(mv.center) elseif kind == "swing" then mv.pivot else CFrame.identity
	for i, p in parts do
		mv.offsets[i] = base:ToObjectSpace(p.CFrame)
	end
	table.insert(movers, mv)
end

for _, d in root:GetDescendants() do
	if d:IsA("Model") and d:GetAttribute("HPMotion") then
		addMover(d)
	end
end

local function step()
	local t = workspace:GetServerTimeNow()
	for _, mv in movers do
		local kind = mv.kind
		if kind == "spin" then
			local angle = (mv.speed * t) % TAU
			local lift = if mv.bob ~= 0 then mv.bob * math.sin(t * 1.7) else 0
			local frame = CFrame.new(mv.center + Vector3.new(0, lift, 0)) * CFrame.Angles(0, angle, 0)
			local w = Vector3.new(0, mv.speed, 0)
			for i, p in mv.parts do
				local cf = frame * mv.offsets[i]
				p.CFrame = cf
				if not p:IsA("Seat") then
					local r = cf.Position - mv.center
					p.AssemblyAngularVelocity = w
					p.AssemblyLinearVelocity = w:Cross(r)
				end
			end
		elseif kind == "slide" then
			local a = TAU * t / mv.period + mv.phase
			local shift = mv.axis * math.sin(a)
			local vel = mv.axis * (TAU / mv.period) * math.cos(a)
			for i, p in mv.parts do
				p.CFrame = mv.offsets[i] + shift
				p.AssemblyLinearVelocity = vel
			end
		elseif kind == "swing" then
			local angle = mv.amp * math.sin(TAU * t / mv.period + mv.phase)
			local frame = mv.pivot * CFrame.Angles(angle, 0, 0)
			for i, p in mv.parts do
				p.CFrame = frame * mv.offsets[i]
			end
		elseif kind == "bob" then
			local lift = Vector3.new(0, mv.amp * math.sin(TAU * t / mv.period + mv.phase), 0)
			for i, p in mv.parts do
				p.CFrame = mv.offsets[i] + lift
			end
		end
	end
end

-- Before physics, so characters standing on moving floors are carried along.
local beforePhysics: RBXScriptSignal = RunService.Stepped
pcall(function()
	beforePhysics = RunService.PreSimulation
end)
beforePhysics:Connect(step)

---------------------------------------------------------------------------
-- Toasts
---------------------------------------------------------------------------

local toastLabel: TextLabel? = nil
local toastToken = 0

local function toast(text: string, color: Color3?)
	if not toastLabel then
		local gui = Instance.new("ScreenGui")
		gui.Name = "HeroParkToast"
		gui.ResetOnSpawn = false
		gui.IgnoreGuiInset = true
		gui.DisplayOrder = 5
		local l = Instance.new("TextLabel")
		l.AnchorPoint = Vector2.new(0.5, 0)
		l.Position = UDim2.new(0.5, 0, 0.16, 0)
		l.Size = UDim2.new(0.6, 0, 0.07, 0)
		l.BackgroundColor3 = Color3.fromRGB(30, 40, 80)
		l.BackgroundTransparency = 0.2
		l.TextColor3 = Color3.new(1, 1, 1)
		l.Font = Enum.Font.FredokaOne
		l.TextScaled = true
		l.Visible = false
		local corner = Instance.new("UICorner")
		corner.CornerRadius = UDim.new(0.3, 0)
		corner.Parent = l
		local stroke = Instance.new("UIStroke")
		stroke.Thickness = 3
		stroke.Color = Color3.fromRGB(255, 196, 46)
		stroke.ApplyStrokeMode = Enum.ApplyStrokeMode.Border
		stroke.Parent = l
		local pad = Instance.new("UIPadding")
		pad.PaddingLeft = UDim.new(0.03, 0)
		pad.PaddingRight = UDim.new(0.03, 0)
		pad.Parent = l
		l.Parent = gui
		gui.Parent = player:WaitForChild("PlayerGui")
		toastLabel = l
	end
	local l = toastLabel :: TextLabel
	toastToken += 1
	local token = toastToken
	l.Text = text
	l.TextColor3 = color or Color3.new(1, 1, 1)
	l.TextTransparency = 0
	l.BackgroundTransparency = 0.2
	l.Visible = true
	task.delay(3.2, function()
		if token ~= toastToken then
			return
		end
		local info = TweenInfo.new(0.5)
		TweenService:Create(l, info, { TextTransparency = 1, BackgroundTransparency = 1 }):Play()
		task.delay(0.55, function()
			if token == toastToken then
				l.Visible = false
			end
		end)
	end)
end

local GOLD = Color3.fromRGB(255, 220, 90)

local remotes = ReplicatedStorage:WaitForChild("Remotes", 30)
local event = remotes and remotes:WaitForChild("HeroPark", 30)
if event and event:IsA("RemoteEvent") then
	event.OnClientEvent:Connect(function(kind: any, payload: any)
		local data = if type(payload) == "table" then payload else {}
		if kind == "checkpoint" then
			local index = tonumber(data.index) or 1
			if index == 1 then
				toast("Hero Training Course: GO! Reach all 5 flags.")
			else
				toast(string.format("Checkpoint %d / %d!", index, tonumber(data.total) or 5), GOLD)
			end
		elseif kind == "back" then
			toast("Soft landing! Back to flag " .. tostring(tonumber(data.index) or 1) .. ".")
		elseif kind == "finish" then
			local text = string.format("Course done in %.1f s!", tonumber(data.seconds) or 0)
			if data.first then
				text ..= string.format(" +%d Glow!", tonumber(data.reward) or 0)
			elseif data.newBest then
				text ..= " New best!"
			else
				text ..= string.format(" Best: %.1f s", tonumber(data.best) or 0)
			end
			toast(text, GOLD)
			local host = root:FindFirstChild("ConfettiHost", true)
			local confetti = host and host:FindFirstChild("Confetti")
			if confetti and confetti:IsA("ParticleEmitter") then
				confetti:Emit(90)
			end
		elseif kind == "chest" then
			if data.first then
				toast(string.format("You found the Secret Falls Cave! +%d Glow!", tonumber(data.reward) or 0), GOLD)
			else
				toast("The chest sparkles. You already found this secret!")
			end
		elseif kind == "boatsFull" then
			toast("All the swan boats are busy. Try again in a moment!")
		end
	end)
end

---------------------------------------------------------------------------
-- Jump pads
---------------------------------------------------------------------------

local lastLaunch = 0
for _, d in root:GetDescendants() do
	if d:IsA("BasePart") and typeof(d:GetAttribute("HPLaunch")) == "Vector3" then
		local launch = d:GetAttribute("HPLaunch") :: Vector3
		d.Touched:Connect(function(hit)
			local character = player.Character
			if not character or not hit:IsDescendantOf(character) then
				return
			end
			local now = os.clock()
			if now - lastLaunch < 0.6 then
				return
			end
			local hrp = character:FindFirstChild("HumanoidRootPart")
			if hrp and hrp:IsA("BasePart") then
				lastLaunch = now
				hrp.AssemblyLinearVelocity = launch
			end
		end)
	end
end

---------------------------------------------------------------------------
-- Splash pad jets take turns
---------------------------------------------------------------------------

local jets: { [number]: { ParticleEmitter } } = { {}, {} }
for _, d in root:GetDescendants() do
	if d:IsA("ParticleEmitter") then
		local g = d:GetAttribute("HPJetGroup")
		if g == 1 or g == 2 then
			table.insert(jets[g], d)
		end
	end
end
task.spawn(function()
	while root.Parent do
		local phase = math.floor(workspace:GetServerTimeNow() / 2.5) % 3
		for g = 1, 2 do
			-- phase 0: group 1, phase 1: group 2, phase 2: all at once.
			local on = phase == 2 or phase == g - 1
			for _, e in jets[g] do
				e.Enabled = on
			end
		end
		task.wait(0.5)
	end
end)

---------------------------------------------------------------------------
-- Zipline and telescope
---------------------------------------------------------------------------

local busy = false

local function zip(prompt: ProximityPrompt)
	local from, to = prompt:GetAttribute("From"), prompt:GetAttribute("To")
	local character = player.Character
	local humanoid = character and character:FindFirstChildOfClass("Humanoid")
	local hrp = character and character:FindFirstChild("HumanoidRootPart")
	if typeof(from) ~= "Vector3" or typeof(to) ~= "Vector3" or not humanoid or not hrp or not hrp:IsA("BasePart") then
		return
	end
	busy = true
	local hang = Vector3.new(0, -3.4, 0)
	local dir = (to - from).Unit
	local flat = Vector3.new(dir.X, 0, dir.Z).Unit
	local speed = 30
	local duration = (to - from).Magnitude / speed
	local started = os.clock()
	humanoid.PlatformStand = true
	local conn
	conn = beforePhysics:Connect(function()
		local a = math.clamp((os.clock() - started) / duration, 0, 1)
		if humanoid.Health <= 0 or not hrp.Parent then
			a = 1
		end
		local eased = a * a * (3 - 2 * a) * 0.35 + a * 0.65
		local pos = from:Lerp(to, eased) + hang
		hrp.CFrame = CFrame.lookAt(pos, pos + flat)
		hrp.AssemblyLinearVelocity = dir * speed
		hrp.AssemblyAngularVelocity = Vector3.zero
		if a >= 1 then
			conn:Disconnect()
			humanoid.PlatformStand = false
			hrp.AssemblyLinearVelocity = flat * 12
			humanoid:ChangeState(Enum.HumanoidStateType.Freefall)
			busy = false
		end
	end)
end

local function telescope(prompt: ProximityPrompt)
	local eye, target = prompt:GetAttribute("Eye"), prompt:GetAttribute("Target")
	local camera = workspace.CurrentCamera
	if typeof(eye) ~= "Vector3" or typeof(target) ~= "Vector3" or not camera then
		return
	end
	busy = true
	local oldType, oldFov = camera.CameraType, camera.FieldOfView
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(eye, target)
	TweenService:Create(camera, TweenInfo.new(1.2, Enum.EasingStyle.Sine), { FieldOfView = 18 }):Play()
	toast("Wow, you can see all of Brightville from here!")
	task.delay(6, function()
		camera.CameraType = oldType
		camera.FieldOfView = oldFov
		busy = false
	end)
end

ProximityPromptService.PromptTriggered:Connect(function(prompt: ProximityPrompt, who: Player)
	if who ~= player or busy or not prompt:IsDescendantOf(root) then
		return
	end
	local kind = prompt:GetAttribute("HPKind")
	if kind == "zip" then
		zip(prompt)
	elseif kind == "telescope" then
		telescope(prompt)
	end
end)
