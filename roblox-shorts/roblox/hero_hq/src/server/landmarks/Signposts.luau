--[[
	Signposts
	---------
	Tall wooden fingerposts at three junctions (plaza, gym path, hill
	entrance). Each arm is a wooden board pointing at a place, with the
	place's name on both faces (zone names come from src/shared/Zones.luau).
	The arms start 6.5 studs up, so they never block anyone walking by.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Layout = require(ReplicatedStorage.Shared.Layout)
local Zones = require(ReplicatedStorage.Shared.Zones)
local Spec = require(script.Parent.LandmarkSpec)

local C = Layout.Colors

local Signposts = {}

local ARM_LENGTH = 6.6
local ARM_STEP = 1.4
local FIRST_ARM = 6.5

local function target(id: string): (string?, Vector3?, Color3?)
	local spot = Spec.SPOTS[id]
	if spot then
		return spot[1], spot[2], spot[3]
	end
	local zone = Zones.byId[id]
	if zone then
		return zone.name, zone.spot, zone.color
	end
	return nil
end

local function fingerpost(parent: Instance, name: string, at: Vector3, targets: { string })
	local m = CityParts.model(parent, name)
	local base = at.Y
	local height = FIRST_ARM + #targets * ARM_STEP + 1.2
	CityParts.standing(m, "SignFooting", Vector3.new(1.8, 0.4, 1.8), at.X, base, at.Z, C.Concrete)
	CityParts.pillar(m, "SignPole", 0.8, height, at.X, base + 0.4, at.Z, C.Wood)
	local capY = base + 0.4 + height
	CityParts.standing(m, "SignCap", Vector3.new(1.2, 0.5, 1.2), at.X, capY, at.Z, Color3.fromRGB(150, 120, 255))
	local gem = CityParts.part(
		m,
		"SignStarGlow",
		Vector3.new(0.9, 0.9, 0.9),
		CFrame.new(at.X, capY + 0.5 + 0.6, at.Z) * CFrame.Angles(math.rad(45), 0, math.rad(45)),
		Color3.fromRGB(255, 224, 120),
		{ material = Enum.Material.Neon, canCollide = false, castShadow = false }
	)
	gem:SetAttribute("QAAllowFloat", true)

	local k = 0
	for _, id in targets do
		local label, point, color = target(id)
		if label and point and color then
			local flat = Vector3.new(point.X - at.X, 0, point.Z - at.Z)
			if flat.Magnitude > 1 then
				local dir = flat.Unit
				local y = base + FIRST_ARM + k * ARM_STEP
				local center = Vector3.new(at.X, y, at.Z) + dir * (ARM_LENGTH / 2 + 0.2)
				-- Local X points at the place; Front (-Z) and Back (+Z) carry the text.
				local cf = CFrame.fromMatrix(center, dir, Vector3.yAxis)
				local arm = CityParts.part(m, "SignArm", Vector3.new(ARM_LENGTH, 1.15, 0.3), cf, C.Wood, {
					castShadow = false,
				})
				-- A coloured tip at the pointing end, like an arrow head.
				CityParts.part(
					m,
					"SignTip",
					Vector3.new(0.8, 0.8, 0.32),
					cf * CFrame.new(ARM_LENGTH / 2, 0, 0) * CFrame.Angles(0, 0, math.rad(45)),
					color,
					CityParts.trim()
				)
				-- A coloured band at the post end, so each arm reads as its place.
				CityParts.part(
					m,
					"SignBand",
					Vector3.new(0.5, 1.2, 0.34),
					cf * CFrame.new(-ARM_LENGTH / 2 + 0.25, 0, 0),
					color,
					CityParts.trim()
				)
				-- From the Front face the tip (+X) is on the viewer's left, from the Back on the right.
				CityParts.sign(arm, Enum.NormalId.Front, "< " .. label, C.Dark)
				CityParts.sign(arm, Enum.NormalId.Back, label .. " >", C.Dark)
				k += 1
			end
		end
	end
	return m
end

function Signposts.build(root: Model): Model
	local m = CityParts.model(root, "Signposts")
	for _, s in Spec.SIGNS do
		fingerpost(m, s.name, s.at, s.targets)
	end
	return m
end

return Signposts
