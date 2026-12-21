--[[
	RooftopRun
	----------
	A mini obby up the outside of the school gym, and a slide back down.

	  * Start pad on the lawn south-west of the gym, by a "ROOFTOP RUN" sign.
	  * 12 floating rainbow platforms zig-zag east along the gym's south wall,
	    2.5 studs higher each time (about 2-stud gaps: easy for kids),
	    up to the flat gym roof (top Y = 32.1). Falling just lands you on grass.
	  * On the roof: a "TOP!" flag. A hidden cluster of Cheer Stars sits at the
	    far (north-east) corner of the roof; the positions live in QuestSpots
	    and the rewards go through the normal StarService checks.
	  * The slide starts from a little deck on the roof's east edge and runs
	    down to the lawn east of the gym. The ramp is tagged "Slide" with a
	    "SlideDir" attribute; the client glides the local character down it.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.CityParts)

local C = Layout.Colors
local FLOOR = Layout.FLOOR_Y
local part, standing = CityParts.part, CityParts.standing

local RooftopRun = {}

local g = Layout.Gym
RooftopRun.ROOF_TOP = g.size.Y + 2.1 -- top of WorldBuilder's RoofTop part (h + 1.5 + 0.6)
RooftopRun.START = Vector3.new(136, 0, 47)
RooftopRun.STEPS = 12
RooftopRun.SLIDE_Z = -9
RooftopRun.PLATFORM = 4 -- platform width (gaps of about 2 studs, 2.5 studs up each time)

local RAINBOW = {
	Color3.fromRGB(255, 100, 100),
	Color3.fromRGB(255, 160, 70),
	Color3.fromRGB(255, 214, 70),
	Color3.fromRGB(130, 210, 100),
	Color3.fromRGB(90, 180, 255),
	Color3.fromRGB(170, 120, 240),
}

-- Centre of the top face of platform i (1..STEPS).
function RooftopRun.platformTop(i: number): Vector3
	local x = 141 + (i - 1) * 6
	local z = if i % 2 == 1 then 41 else 35
	return Vector3.new(x, 2.5 * i, z)
end

local function obby(parent: Instance)
	local m = CityParts.model(parent, "RooftopRun")
	local s = RooftopRun.START
	standing(m, "StartPad", Vector3.new(6, 0.6, 6), s.X, 0, s.Z, C.Gold)
	-- Start sign, facing north (towards the gym path).
	for _, dx in { -3.2, 3.2 } do
		standing(m, "StartSignPost", Vector3.new(0.5, 8.4, 0.5), s.X + dx, 0, s.Z + 4, C.White)
	end
	local board =
		part(m, "StartSign", Vector3.new(7.4, 2.4, 0.4), CFrame.new(s.X, 7.4, s.Z + 4), C.Red, { castShadow = false })
	CityParts.sign(board, Enum.NormalId.Front, "ROOFTOP RUN", C.White)
	CityParts.sign(board, Enum.NormalId.Back, "ROOFTOP RUN", C.White)

	for i = 1, RooftopRun.STEPS do
		local top = RooftopRun.platformTop(i)
		local step = part(
			m,
			"Platform",
			Vector3.new(RooftopRun.PLATFORM, 1, RooftopRun.PLATFORM),
			CFrame.new(top.X, top.Y - 0.5, top.Z),
			RAINBOW[(i - 1) % #RAINBOW + 1],
			{ castShadow = false }
		)
		-- Floats on purpose (obby step); tells the QA harness not to flag it.
		-- Last jump: platform 12 (z 33..37, top 30) to the roof edge (z 31.2,
		-- top 32.0-32.1) is about 1.8 studs across and 2.1 up.
		step:SetAttribute("QAAllowFloat", true)
	end

	-- "TOP!" flag on the roof, just above the last platform.
	local roof = RooftopRun.ROOF_TOP
	local fx, fz = 201, 26
	standing(m, "FlagPole", Vector3.new(0.35, 8, 0.35), fx, roof, fz, C.White, { castShadow = false })
	local flag = part(
		m,
		"Flag",
		Vector3.new(3.2, 2, 0.15),
		CFrame.new(fx - 1.75, roof + 7, fz),
		C.Gold,
		{ canCollide = false, castShadow = false }
	)
	CityParts.sign(flag, Enum.NormalId.Back, "TOP!", C.Red)
	CityParts.sign(flag, Enum.NormalId.Front, "TOP!", C.Red)
	return m
end

local function slide(parent: Instance)
	local m = CityParts.model(parent, "GymSlide")
	local roof = RooftopRun.ROOF_TOP
	local z = RooftopRun.SLIDE_Z
	local width = 6
	local eastEdge = g.center.X + g.size.X / 2 + 3.3 -- just past WorldBuilder's RoofEdge (x 208.2)

	-- Deck on the roof's east edge.
	local deckLen = 3.7
	part(
		m,
		"SlideDeck",
		Vector3.new(deckLen, 1, width),
		CFrame.new(eastEdge + deckLen / 2, roof - 0.5, z),
		Color3.fromRGB(90, 180, 255)
	)
	for _, side in { -1, 1 } do
		part(
			m,
			"DeckRail",
			Vector3.new(deckLen, 2, 0.5),
			CFrame.new(eastEdge + deckLen / 2, roof + 1, z + side * (width / 2 + 0.25)),
			C.White
		)
	end
	-- An arch over the top of the slide.
	for _, side in { -1, 1 } do
		standing(
			m,
			"SlideArchPost",
			Vector3.new(0.5, 7, 0.5),
			eastEdge + 0.4,
			roof,
			z + side * (width / 2 + 0.75),
			C.Red,
			{ castShadow = false }
		)
	end
	local sign = part(
		m,
		"SlideSign",
		Vector3.new(0.4, 1.8, width + 2),
		CFrame.new(eastEdge + 0.4, roof + 7.6, z),
		C.Gold,
		{ castShadow = false }
	)
	CityParts.sign(sign, Enum.NormalId.Left, "SLIDE!", C.Red) -- -X: seen from the roof
	CityParts.sign(sign, Enum.NormalId.Right, "SLIDE!", C.Red)

	-- The ramp: its top face runs from the deck down to the lawn.
	local a = Vector3.new(eastEdge + deckLen, roof, z)
	local b = Vector3.new(a.X + 60, FLOOR + 0.8, z)
	local dir = (b - a).Unit
	local len = (b - a).Magnitude
	local frame = CFrame.lookAt((a + b) / 2, (a + b) / 2 + dir)
	local ramp = part(
		m,
		"SlideRamp",
		Vector3.new(width, 0.6, len + 0.4),
		frame * CFrame.new(0, -0.3, 0),
		Color3.fromRGB(255, 196, 46),
		{ castShadow = false }
	)
	ramp:SetAttribute("SlideDir", dir)
	ramp:SetAttribute("SlideSpeed", 55)
	CollectionService:AddTag(ramp, "Slide")
	for _, side in { -1, 1 } do
		part(
			m,
			"SlideRail",
			Vector3.new(0.5, 2, len),
			frame * CFrame.new(side * (width / 2 + 0.25), 0.7, 0),
			C.Red,
			{ castShadow = false }
		)
	end
	-- Two legs under the ramp.
	for _, t in { 0.3, 0.62 } do
		local p = a + (b - a) * t
		local legTop = p.Y - 0.8
		standing(m, "SlideLeg", Vector3.new(0.9, legTop, 0.9), p.X, 0, z, Color3.fromRGB(190, 194, 204), {
			material = Enum.Material.Metal,
		})
	end
	-- A flat run-out at the bottom.
	part(
		m,
		"SlideRunout",
		Vector3.new(14, b.Y, width + 1),
		CFrame.new(b.X + 7, b.Y / 2, z),
		Color3.fromRGB(150, 210, 240),
		{ material = Enum.Material.Fabric }
	)
	return m
end

function RooftopRun.build(parent: Instance): Model
	local m = CityParts.model(parent, "RooftopAndSlide")
	obby(m)
	slide(m)
	return m
end

return RooftopRun
