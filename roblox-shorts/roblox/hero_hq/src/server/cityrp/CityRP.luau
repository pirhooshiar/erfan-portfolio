--[[
	CityRP - Hero Street (City Life, Dec 21)
	----------------------------------------
	Walk-in job buildings for pretend play, inspired by how big city-roleplay
	hangouts work (jobs, public buildings), nothing copied. Zone "HeroStreet"
	(Zones.luau): X 220..370, Z 95..300. Main structures stay at X <= 340.

	  * Hero Street: a side road running south (+Z) from Main Street's south
	    sidewalk at X 240..252, Z 90..262, with sidewalks (X 236..240 and
	    252..256), a welcome arch (a T-junction look), a crosswalk, lamps,
	    benches, trees, and Hero Square at the end (Z 266..294).
	  * Buildings (Buildings.luau): Sunny Corner Market, Hero Clinic, Sparky
	    Fire Station, and the Job Center kiosk (free job hats, JobHats.luau).
	  * Interactions (all server-side ProximityPrompts, rate-limited):
	      siren   - the fire truck's light bar flashes (lights only)
	      bell    - the station bell swings
	      checkup - a clinic bed monitor says "All better!"; the player's own
	                screen gets a floating message and sparkles (CityRP.client)
	      checkout- the market register screen says thank you
	      hat:<id>/hatoff - wear / take off a free job hat ("JobHat")
	  * Remote: ReplicatedStorage.Remotes.CityRPFx (server -> client only).

	Everything lives under workspace.BrightvilleHeroStreet; build() skips if it
	already exists. Lights follow the clock like Decor's street lamps.
]]

local Lighting = game:GetService("Lighting")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local DayNight = require(script.Parent.Parent.city.DayNight)
local RateLimiter = require(script.Parent.Parent.RateLimiter)
local Kit = require(script.Parent.Kit)
local Buildings = require(script.Parent.Buildings)
local JobHats = require(script.Parent.JobHats)

local K = Kit.Colors
local B = Kit.box
local TRIM = Kit.trim()

local CityRP = {}

CityRP.ROOT_NAME = "BrightvilleHeroStreet"

---------------------------------------------------------------------------
-- Street
---------------------------------------------------------------------------

local function street(root: Instance)
	local s = Kit.model(root, "Street")
	-- Road, sidewalks and the mouth where it meets Main Street.
	B(s, "HeroStreetRoad", 240, 252, 0, 0.3, 90, 262, K.Asphalt)
	B(s, "RoadMouth", 240, 252, 0.4, 0.45, 86, 90, K.Asphalt, TRIM)
	B(s, "Sidewalk", 236, 240, 0, 0.4, 90, 262, K.Concrete)
	B(s, "Sidewalk", 252, 256, 0, 0.4, 90, 262, K.Concrete)
	B(s, "Sidewalk", 236, 256, 0, 0.4, 262, 266, K.Concrete)
	for z = 110, 250, 14 do
		B(s, "RoadLineDash", 245.8, 246.2, 0.3, 0.32, z, z + 6, K.Gold, TRIM)
	end
	for x = 240.5, 250.5, 2 do
		B(s, "Crosswalk", x, x + 1, 0.3, 0.33, 96, 102, K.White, TRIM)
	end

	-- Welcome arch over the street entrance.
	local arch = Kit.model(s, "WelcomeArch")
	B(arch, "ArchPost", 237.5, 238.5, 0.4, 15, 93, 94, K.White)
	B(arch, "ArchPost", 253.5, 254.5, 0.4, 15, 93, 94, K.White)
	local beam = B(arch, "ArchSign", 237.5, 254.5, 15, 17.4, 92.8, 94.2, K.Red)
	CityParts.sign(beam, Enum.NormalId.Front, "Hero Street", K.White)
	CityParts.sign(beam, Enum.NormalId.Back, "Hero Street", K.White)

	-- Lamps on both sidewalks (lanterns hang over the road).
	for _, z in { 130, 175, 220, 255 } do
		Kit.lamp(s, 238.6, 0.4, z, 1, 0)
	end
	for _, z in { 104, 152, 200, 248 } do
		Kit.lamp(s, 253.4, 0.4, z, -1, 0)
	end

	-- West verge: trees and benches facing the street.
	for _, z in { 140, 165, 190, 215, 240 } do
		Kit.tree(s, 228, 0, z, 1)
	end
	for _, z in { 152.5, 202.5, 227.5 } do
		Kit.bench(s, 233, 0, z, math.rad(-90))
	end
	-- Trees between and behind the buildings.
	Kit.tree(s, 280, 0, 137, 0.8)
	Kit.tree(s, 280, 0, 190, 0.9)
	for _, z in { 110, 150, 185, 225, 262 } do
		Kit.tree(s, 326, 0, z, 1.1)
	end

	-- A fire hydrant by the station.
	local hy = Kit.model(s, "Hydrant")
	Kit.pillar(hy, "HydrantBody", 1.2, 2.2, 258, 0, 252, K.Red)
	Kit.disc(hy, "HydrantCap", 1.5, 0.4, 258, 2.6, 252, K.Gold)
	B(hy, "HydrantNozzle", 256.8, 257.4, 1.2, 1.7, 251.75, 252.25, K.Gold, TRIM)

	-- Hero Square at the end of the street.
	local sq = Kit.model(root, "HeroSquare")
	B(sq, "SquarePaving", 228, 300, 0, 0.4, 266, 294, K.Paving)
	Kit.pillar(sq, "Planter", 10, 1.4, 264, 0.4, 280, K.Wood)
	Kit.disc(sq, "PlanterGrass", 9, 0.1, 264, 1.9, 280, K.Grass, TRIM)
	Kit.tree(sq, 264, 1.9, 280, 1.3)
	Kit.bench(sq, 264, 0.4, 272, math.pi, K.Red)
	Kit.bench(sq, 264, 0.4, 288, 0, K.Royal)
	Kit.bench(sq, 254, 0.4, 280, math.rad(-90), K.Mint)
	Kit.bench(sq, 274, 0.4, 280, math.rad(90), K.Gold)
	Kit.lamp(sq, 232, 0.4, 290, 1, 0)
	Kit.lamp(sq, 296, 0.4, 270, -1, 0)
	for i, p in { { 236, 274 }, { 292, 274 }, { 236, 288 }, { 292, 288 } } do
		B(sq, "FlowerBox", p[1] - 2, p[1] + 2, 0.4, 1.6, p[2] - 1, p[2] + 1, K.Wood)
		B(
			sq,
			"Flowers",
			p[1] - 1.8,
			p[1] + 1.8,
			1.6,
			2.1,
			p[2] - 0.8,
			p[2] + 0.8,
			({ K.Pink, K.Butter, K.Purple, K.Orange })[i],
			TRIM
		)
	end
	B(sq, "SquareSignPost", 249.6, 250.4, 0.4, 6, 292.6, 293.4, K.Steel)
	Kit.signBoard(sq, "SquareSign", 246, 254, 6, 8, 292.7, 293.3, Enum.NormalId.Front, "Hero Square", K.Gold, K.Royal)
end

---------------------------------------------------------------------------
-- Night lights (same rule as Decor's street lamps)
---------------------------------------------------------------------------

local function applyNight()
	local night = DayNight.isNight(Lighting.ClockTime)
	for _, l in Kit.lights do
		if l.outdoor then
			l.light.Enabled = night
		else
			l.light.Brightness = if night then 1.4 else 0.7
		end
		l.bulb.Material = if night then Enum.Material.Neon else Enum.Material.SmoothPlastic
	end
end

---------------------------------------------------------------------------
-- build
---------------------------------------------------------------------------

function CityRP.build()
	if workspace:FindFirstChild(CityRP.ROOT_NAME) then
		return
	end
	local before = CityParts.count
	local root = Instance.new("Model")
	root.Name = CityRP.ROOT_NAME
	street(root)
	Buildings.market(root)
	Buildings.clinic(root)
	Buildings.fireStation(root)
	Buildings.jobCenter(root)
	root:SetAttribute("PartCount", CityParts.count - before)
	root.Parent = workspace
	applyNight()
	print(string.format("[CityRP] Hero Street ready: %d parts.", CityParts.count - before))
end

---------------------------------------------------------------------------
-- init: prompts, remote, lights
---------------------------------------------------------------------------

local function labelOf(part: Instance): TextLabel?
	local gui = part:FindFirstChildWhichIsA("SurfaceGui")
	local label = gui and gui:FindFirstChild("Label")
	return if label and label:IsA("TextLabel") then label else nil
end

-- Shows `text` on a screen for a moment, then puts the old text back.
local busyScreens: { [Instance]: boolean } = {}
local function flashScreen(part: Instance, text: string, seconds: number)
	local label = labelOf(part)
	if not label or busyScreens[part] then
		return
	end
	busyScreens[part] = true
	local old = label.Text
	label.Text = text
	task.delay(seconds, function()
		label.Text = old
		busyScreens[part] = nil
	end)
end

local sirenOn = false
local function siren(truck: Instance)
	if sirenOn then
		return
	end
	local bars: { BasePart } = {}
	for _, d in truck:GetChildren() do
		if d.Name == "LightBar" and d:IsA("BasePart") then
			table.insert(bars, d)
		end
	end
	if #bars == 0 then
		return
	end
	sirenOn = true
	task.spawn(function()
		for i = 1, 20 do
			for j, bar in bars do
				local on = (i + j) % 2 == 0
				bar.Material = if on then Enum.Material.Neon else Enum.Material.SmoothPlastic
				local light = bar:FindFirstChild("Flash")
				if light and light:IsA("PointLight") then
					light.Enabled = on
				end
			end
			task.wait(0.3)
		end
		for _, bar in bars do
			bar.Material = Enum.Material.SmoothPlastic
			local light = bar:FindFirstChild("Flash")
			if light and light:IsA("PointLight") then
				light.Enabled = false
			end
		end
		sirenOn = false
	end)
end

local bellBusy = false
local function ringBell(swing: Instance)
	if bellBusy then
		return
	end
	local parts: { [BasePart]: CFrame } = {}
	local bar: BasePart? = nil
	for _, d in swing:GetDescendants() do
		if d:IsA("BasePart") then
			parts[d] = d.CFrame
		end
	end
	local yoke = swing:FindFirstChild("Yoke")
	if yoke and yoke:IsA("BasePart") then
		bar = yoke
	end
	if not bar then
		return
	end
	bellBusy = true
	local pivot = CFrame.new(bar.Position + Vector3.new(0, bar.Size.Y / 2, 0))
	task.spawn(function()
		for _, a in { 14, -12, 10, -8, 6, -4, 2, 0 } do
			local rot = pivot * CFrame.Angles(math.rad(a), 0, 0) * pivot:Inverse()
			for p, cf in parts do
				p.CFrame = rot * cf
			end
			task.wait(0.12)
		end
		for p, cf in parts do
			p.CFrame = cf
		end
		bellBusy = false
	end)
end

local initDone = false

function CityRP.init()
	if initDone then
		return
	end
	initDone = true

	-- Remote (server -> client only; the client never sends anything).
	local remotes = ReplicatedStorage:FindFirstChild("Remotes")
	if not remotes then
		remotes = Instance.new("Folder")
		remotes.Name = "Remotes"
		remotes.Parent = ReplicatedStorage
	end
	local fx = remotes:FindFirstChild("CityRPFx") :: RemoteEvent?
	if not fx then
		local ev = Instance.new("RemoteEvent")
		ev.Name = "CityRPFx"
		ev.Parent = remotes
		fx = ev
	end

	applyNight()
	Lighting:GetPropertyChangedSignal("ClockTime"):Connect(applyNight)

	local root = workspace:FindFirstChild(CityRP.ROOT_NAME)
	if not root then
		return
	end

	local hatLimit = RateLimiter.new(8, 10, 0.6)
	local funLimit = RateLimiter.new(6, 15, 1.5)
	Players.PlayerRemoving:Connect(function(player)
		hatLimit:clear(player.UserId)
		funLimit:clear(player.UserId)
	end)

	local function onTrigger(prompt: ProximityPrompt, id: string, player: Player)
		local character = player.Character
		if id:sub(1, 4) == "hat:" or id == "hatoff" then
			if not character or not hatLimit:check(player.UserId) then
				return
			end
			if id == "hatoff" then
				JobHats.remove(character)
			else
				JobHats.toggle(character, id:sub(5))
			end
			return
		end
		if not funLimit:check(player.UserId) then
			return
		end
		local part = prompt.Parent
		if not part then
			return
		end
		if id == "siren" then
			local truck = part:FindFirstAncestor("FireTruck")
			if truck then
				siren(truck)
			end
		elseif id == "bell" then
			local swing = part:FindFirstAncestor("Swing")
			if swing then
				ringBell(swing)
			end
		elseif id == "checkup" then
			flashScreen(part, "All better! ♥", 2.5)
			if fx then
				fx:FireClient(player, "checkup")
			end
		elseif id == "checkout" then
			flashScreen(part, "Beep! Thanks!", 2)
		end
	end

	for _, d in root:GetDescendants() do
		if d:IsA("ProximityPrompt") then
			local id = d:GetAttribute("HeroStreetAction")
			if type(id) == "string" then
				d.Triggered:Connect(function(player: Player)
					local ok, err = pcall(onTrigger, d, id, player)
					if not ok then
						warn("[CityRP] prompt " .. id .. ": " .. tostring(err))
					end
				end)
			end
		end
	end
end

return CityRP
