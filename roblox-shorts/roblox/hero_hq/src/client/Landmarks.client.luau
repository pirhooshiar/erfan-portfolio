--[[
	Landmarks (client)
	------------------
	Local effects for Starlight Hill (built by src/server/landmarks/):
	  * lantern waves: glowing paper lanterns drift up from the hill and fade
	    out high in the sky, then are destroyed (local parts only),
	  * a single lantern when someone uses the lantern stand,
	  * the telescope sky view: the camera looks up into a starry sky with a
	    moon for a few seconds, then goes back to normal,
	  * the star beacon on the observatory twinkles at night.
	Everything here only listens to the server (RemoteEvent LandmarkFX);
	nothing is ever sent back.
]]

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local player = Players.LocalPlayer

local root = workspace:WaitForChild("BrightvilleLandmarks", 60)
if not root then
	return
end
local remotes = ReplicatedStorage:WaitForChild("Remotes", 30)
local remote = remotes and remotes:WaitForChild("LandmarkFX", 30)
if not remote or not remote:IsA("RemoteEvent") then
	return
end

local launchAttr = root:GetAttribute("LaunchPoint")
local LAUNCH: Vector3 = if typeof(launchAttr) == "Vector3" then launchAttr else Vector3.new(305, 10, -150)
local campAttr = root:GetAttribute("CampfirePoint")
local CAMP: Vector3 = if typeof(campAttr) == "Vector3" then campAttr else Vector3.new(250, 0, -95)

local LANTERN_COLORS = {
	Color3.fromRGB(255, 186, 96),
	Color3.fromRGB(255, 150, 120),
	Color3.fromRGB(255, 214, 120),
	Color3.fromRGB(255, 160, 200),
}
local MAX_LANTERNS = 70

local fxFolder = Instance.new("Folder")
fxFolder.Name = "LandmarkFXLocal"
fxFolder.Parent = workspace

local active = 0

---------------------------------------------------------------------------
-- Lanterns
---------------------------------------------------------------------------

local function floatLantern(from: Vector3, colorIndex: number, rng: Random, withLight: boolean)
	if active >= MAX_LANTERNS then
		return
	end
	active += 1
	local lantern = Instance.new("Part")
	lantern.Name = "FloatingLantern"
	lantern.Size = Vector3.new(1.3, 1.7, 1.3)
	lantern.Color = LANTERN_COLORS[(colorIndex - 1) % #LANTERN_COLORS + 1]
	lantern.Material = Enum.Material.Neon
	lantern.Transparency = 0.15
	lantern.Anchored = true
	lantern.CanCollide = false
	lantern.CanTouch = false
	lantern.CanQuery = false
	lantern.CastShadow = false
	lantern.CFrame = CFrame.new(from) * CFrame.Angles(0, rng:NextNumber(0, math.pi), 0)
	if withLight then
		local light = Instance.new("PointLight")
		light.Color = lantern.Color
		light.Range = 10
		light.Brightness = 1
		light.Shadows = false
		light.Parent = lantern
	end
	lantern.Parent = fxFolder

	local rise = rng:NextNumber(90, 140)
	local drift = Vector3.new(rng:NextNumber(-30, 10), 0, rng:NextNumber(-10, 30))
	local duration = rng:NextNumber(22, 30)
	local goal = CFrame.new(from + drift + Vector3.new(0, rise, 0))
		* CFrame.Angles(0, rng:NextNumber(0, 2 * math.pi), 0)
	local move = TweenService:Create(
		lantern,
		TweenInfo.new(duration, Enum.EasingStyle.Sine, Enum.EasingDirection.In),
		{ CFrame = goal }
	)
	move:Play()
	-- Fade out over the last third.
	task.delay(duration * 0.66, function()
		if lantern.Parent then
			TweenService:Create(lantern, TweenInfo.new(duration * 0.34), { Transparency = 1 }):Play()
		end
	end)
	task.delay(duration + 0.2, function()
		lantern:Destroy()
		active -= 1
	end)
end

local function lanternWave(seed: number)
	local rng = Random.new(seed)
	local count = 22
	for i = 1, count do
		-- Most rise from around the hill top, a few from the campfire circle.
		local origin: Vector3
		if i % 4 == 0 then
			local a = rng:NextNumber(0, 2 * math.pi)
			local r = rng:NextNumber(2, 9)
			origin = CAMP + Vector3.new(math.cos(a) * r, 3, math.sin(a) * r)
		else
			local a = rng:NextNumber(0, 2 * math.pi)
			local r = rng:NextNumber(3, 18)
			origin = LAUNCH + Vector3.new(math.cos(a) * r, rng:NextNumber(0, 2), math.sin(a) * r)
		end
		local delayS = rng:NextNumber(0, 8)
		local colorIndex = rng:NextInteger(1, #LANTERN_COLORS)
		task.delay(delayS, floatLantern, origin, colorIndex, Random.new(rng:NextInteger(1, 1e6)), i % 3 == 0)
	end
end

---------------------------------------------------------------------------
-- Telescope sky view
---------------------------------------------------------------------------

local gazing = false

local function toast(text: string, seconds: number)
	local gui = Instance.new("ScreenGui")
	gui.Name = "StarGazeToast"
	gui.ResetOnSpawn = false
	local label = Instance.new("TextLabel")
	label.AnchorPoint = Vector2.new(0.5, 0)
	label.Position = UDim2.new(0.5, 0, 0.08, 0)
	label.Size = UDim2.new(0.6, 0, 0, 44)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = Color3.fromRGB(255, 240, 200)
	label.TextStrokeTransparency = 0.4
	label.Text = text
	label.Parent = gui
	gui.Parent = player:WaitForChild("PlayerGui")
	task.delay(seconds, function()
		gui:Destroy()
	end)
end

local function starGaze()
	if gazing then
		return
	end
	local camera = workspace.CurrentCamera
	local scope = root:FindFirstChild("StarGaze", true)
	if not camera or not scope then
		return
	end
	local eye = scope:GetAttribute("Eye")
	local look = scope:GetAttribute("Look")
	if typeof(eye) ~= "Vector3" or typeof(look) ~= "Vector3" then
		return
	end
	gazing = true

	-- A local sky: stars on a far dome in front of the telescope, and a moon.
	local sky = Instance.new("Folder")
	sky.Name = "StarGazeSky"
	sky.Parent = fxFolder
	local rng = Random.new()
	local forward = (look :: Vector3).Unit
	local right = forward:Cross(Vector3.yAxis).Unit
	local up = right:Cross(forward).Unit
	local stars: { BasePart } = {}
	for _ = 1, 60 do
		local p = Instance.new("Part")
		p.Name = "SkyStar"
		p.Shape = Enum.PartType.Ball
		local size = rng:NextNumber(0.8, 2.2)
		p.Size = Vector3.new(size, size, size)
		p.Material = Enum.Material.Neon
		p.Color = if rng:NextNumber() < 0.2 then Color3.fromRGB(190, 210, 255) else Color3.fromRGB(255, 250, 225)
		p.Anchored = true
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.CastShadow = false
		local offset = right * rng:NextNumber(-150, 150) + up * rng:NextNumber(-90, 90)
		p.Position = eye + forward * 320 + offset
		p.Parent = sky
		table.insert(stars, p)
	end
	local moon = Instance.new("Part")
	moon.Name = "SkyMoon"
	moon.Shape = Enum.PartType.Ball
	moon.Size = Vector3.new(26, 26, 26)
	moon.Material = Enum.Material.Neon
	moon.Color = Color3.fromRGB(250, 244, 220)
	moon.Anchored = true
	moon.CanCollide = false
	moon.CanTouch = false
	moon.CanQuery = false
	moon.CastShadow = false
	moon.Position = eye + forward * 330 + right * 55 + up * 25
	moon.Parent = sky

	-- Darken the view a little in daytime so the stars show.
	local tint = Instance.new("ColorCorrectionEffect")
	tint.Name = "StarGazeTint"
	local clock = Lighting.ClockTime
	local daytime = clock >= 6 and clock < 18.5
	tint.Brightness = if daytime then -0.35 else 0
	tint.TintColor = if daytime then Color3.fromRGB(150, 160, 255) else Color3.fromRGB(235, 235, 255)
	tint.Parent = Lighting

	local oldType, oldFov = camera.CameraType, camera.FieldOfView
	camera.CameraType = Enum.CameraType.Scriptable
	camera.CFrame = CFrame.lookAt(eye, eye + forward)
	TweenService:Create(camera, TweenInfo.new(4.5, Enum.EasingStyle.Sine), {
		CFrame = CFrame.lookAt(eye, eye + forward * 100 + right * 18 + up * 6),
		FieldOfView = 40,
	}):Play()
	toast("Wow! Stars over Brightville", 4)

	local twinkling = true
	task.spawn(function()
		while twinkling do
			for _ = 1, 6 do
				local s = stars[rng:NextInteger(1, #stars)]
				s.Transparency = if s.Transparency > 0 then 0 else 0.6
			end
			task.wait(0.15)
		end
	end)

	task.delay(6, function()
		twinkling = false
		camera.CameraType = oldType
		camera.FieldOfView = oldFov
		tint:Destroy()
		sky:Destroy()
		gazing = false
	end)
end

---------------------------------------------------------------------------
-- Messages from the server
---------------------------------------------------------------------------

remote.OnClientEvent:Connect(function(kind: any, a: any, b: any)
	if kind == "wave" and type(a) == "number" then
		lanternWave(a)
	elseif kind == "release" and typeof(a) == "Vector3" then
		local idx = if type(b) == "number" then b else 1
		floatLantern(a, idx, Random.new(), true)
	elseif kind == "gaze" then
		starGaze()
	end
end)

---------------------------------------------------------------------------
-- Star beacon twinkle at night
---------------------------------------------------------------------------

local beacon = root:FindFirstChild("StarBeacon", true)
local core = beacon and beacon:FindFirstChild("StarCore")
local beaconLight = core and core:FindFirstChildOfClass("PointLight")
if beaconLight then
	task.spawn(function()
		local t = 0
		while beaconLight.Parent do
			t += 0.1
			if workspace:GetAttribute("NightEvent") == "Lanterns" then
				beaconLight.Brightness = 2.6 + math.sin(t * 2.2) * 0.8
			end
			task.wait(0.1)
		end
	end)
end
