--[[
	LandmarkSpec
	------------
	Where everything in Starlight Hill sits (zone "StarlightHill" in
	src/shared/Zones.luau: X 220..370, Z -175..-30, ground top Y 0).

	Note: WorldBuilder's big backdrop "Hill" ball (centre (330, -48, -60),
	diameter 160, not solid) pokes out of the ground inside the north-east of
	the zone (a circle of radius ~64 around (330, -60)). Nothing is built
	inside that circle; the stepped hill sits south of it and the campfire and
	hangouts sit in the west strip of the zone.
]]

local LandmarkSpec = {}

LandmarkSpec.MODEL_NAME = "BrightvilleLandmarks"
LandmarkSpec.REMOTE_NAME = "LandmarkFX"

-- Stepped hill: three tiers, each 3 studs tall, plus a straight run of three
-- ramps up the west side along Z = RAMP_Z.
LandmarkSpec.TIERS = {
	-- { minX, maxX, minZ, maxZ, bottomY, topY }
	{ 276, 334, -172, -128, 0, 3 },
	{ 288, 322, -164, -136, 3, 6 },
	{ 300, 318, -158, -142, 6, 9 },
}
LandmarkSpec.RAMP_Z = -150
LandmarkSpec.RAMP_WIDTH = 6
LandmarkSpec.RAMPS = {
	-- { lowX, highX, bottomY } (each rises 3 studs toward +X)
	{ 267, 276, 0 },
	{ 279, 288, 3 },
	{ 291, 300, 6 },
}
LandmarkSpec.HILL_TOP = 9

LandmarkSpec.OBSERVATORY = Vector3.new(312, 9, -150) -- base centre on the top tier
LandmarkSpec.TELESCOPE = Vector3.new(305, 9, -155.5) -- pedestal base
LandmarkSpec.LAUNCH = Vector3.new(305, 10, -150) -- lanterns rise around here

LandmarkSpec.CAMPFIRE = Vector3.new(250, 0, -95)
LandmarkSpec.HAMMOCKS = { Vector3.new(252, 0, -118), Vector3.new(252, 0, -128) }
LandmarkSpec.BEANBAGS = { Vector3.new(241, 0, -138), Vector3.new(246.5, 0, -140), Vector3.new(252, 0, -138) }
LandmarkSpec.PICNIC = Vector3.new(247, 0, -163)
LandmarkSpec.LANTERN_STAND = Vector3.new(262, 0, -161)

-- Walkway (flat slabs on the grass), { minX, maxX, minZ, maxZ }.
LandmarkSpec.PATH = {
	{ 115, 121, -37.5, -8.2 }, -- north from the gym path, west of the gym
	{ 115, 233, -37.5, -32.5 }, -- east along the gym's north wall
	{ 227, 233, -153, -37.5 }, -- south through the zone
	{ 233, 267, -153, -147 }, -- east to the hill ramps
	{ 233, 240.5, -97, -93 }, -- spur to the campfire circle
}
LandmarkSpec.ARCH_Z = -56
LandmarkSpec.PATH_LAMPS = {
	Vector3.new(150, 0, -39.5),
	Vector3.new(185, 0, -39.5),
	Vector3.new(214, 0, -39.5),
	Vector3.new(235, 0, -72),
	Vector3.new(225, 0, -110),
	Vector3.new(235, 0, -128),
	Vector3.new(225, 0, -146),
	Vector3.new(255, 0, -155),
}

-- Fingerposts: where they stand and which places their arms point to.
-- A target is a Zones id, or { label, point, color } for a spot on the hill.
LandmarkSpec.SIGNS = {
	{
		name = "PlazaSign",
		at = Vector3.new(44, 0.2, -40),
		targets = { "StarlightHill", "Gym", "HeroPark", "Boardwalk", "PlayPark", "GameGrove" },
	},
	{
		name = "GymSign",
		at = Vector3.new(138, 0, -44),
		targets = { "StarlightHill", "Plaza", "HeroPark", "Boardwalk" },
	},
	{
		name = "HillSign",
		at = Vector3.new(223.5, 0, -50),
		targets = { "Observatory", "Campfire", "Plaza", "Gym" },
	},
}
LandmarkSpec.SPOTS = {
	Observatory = { "Observatory", Vector3.new(305, 0, -150), Color3.fromRGB(150, 120, 255) },
	Campfire = { "Campfire", Vector3.new(250, 0, -95), Color3.fromRGB(255, 140, 60) },
}

-- Night lantern show.
LandmarkSpec.WAVE_EVERY = 80 -- seconds between lantern waves at night
LandmarkSpec.FIRST_WAVE_DELAY = 6

function LandmarkSpec.isNight(clock: number): boolean
	return clock >= 18.5 or clock < 5.5
end

return LandmarkSpec
