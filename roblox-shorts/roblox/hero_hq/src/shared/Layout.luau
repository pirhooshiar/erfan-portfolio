--[[
	Layout
	------
	One place for every important position in Brightville.

	The WorldBuilder, the NPC builder and the film-set CameraRig all read from
	this file, so if you move something here, the map, the characters and the
	preset camera shots all move together.

	Coordinate notes:
	  * The ground top is at Y = 0. Floors (plaza paving, gym floor) top out at FLOOR_Y.
	  * -Z is "north" (towards the stadium and the giant screen).
	  * +X is "east" (towards the school gym).
]]

local Layout = {}

-- Height of the walkable floor surfaces (plaza paving and gym floor).
Layout.FLOOR_Y = 0.2

-- Where players spawn (the SpawnLocation part's centre). In the town plaza.
Layout.Spawn = Vector3.new(0, 0.5, 30)

-- Town plaza: a square of paving around a fountain.
Layout.Plaza = {
	center = Vector3.new(0, 0, 0),
	size = 130,
}

-- Small stadium edge: an arc of stepped bleachers on the north side of the plaza.
-- The bleachers face the plaza, so the plaza works like the "field".
Layout.Stadium = {
	center = Vector3.new(0, 0, -10), -- centre of the arc
	innerRadius = 62,
	rows = 7,
	rowDepth = 3,
	rowRise = 1.8,
	arcDegrees = 100,
	segments = 14,
}

-- Giant screen above the stadium, facing the plaza (+Z).
Layout.Screen = {
	position = Vector3.new(0, 40, -97),
	size = Vector2.new(48, 27),
}

-- Ferris wheel silhouette, north-west of the plaza. The wheel spins in the X/Y plane.
Layout.Ferris = {
	center = Vector3.new(-112, 36, -45),
	radius = 28,
	carts = 10,
	spokes = 8,
	rimSegments = 16,
}

-- Code kiosk in the plaza (also opens the code box with a prompt).
Layout.Kiosk = Vector3.new(16, 0, 20)

-- Path from the plaza to the gym door.
Layout.Path = {
	from = Vector3.new(65, 0, 0),
	to = Vector3.new(124, 0, 0),
	width = 14,
}

-- School gym. Interior runs X 125..205, Z -28..28. Door in the west wall (facing the plaza).
Layout.Gym = {
	center = Vector3.new(165, 0, 0),
	size = Vector3.new(80, 30, 56),
	doorWidth = 18,
	doorHeight = 14,
	bleacherRows = 5,
	scoreboard = Vector3.new(165, 20, -24),
	rope = Vector3.new(182, 0, 10),
}

-- Main street along the south side of the plaza (runs east-west).
-- Road surface is Z 74..86; sidewalks (top Y 0.4) are Z 70..74 and 86..90.
-- A zebra crosswalk sits at X = 0, lined up with the plaza's south entrance.
-- The grass strip Z 65..70 between the plaza and the north sidewalk is left free.
Layout.Road = {
	z = 80, -- centre line
	width = 12,
	sidewalk = 4, -- width of each sidewalk
	from = -378,
	to = 378,
	crosswalkWidth = 10,
}

-- The dance stage in the plaza (built by src/server/city/DanceStage.luau; its
-- front faces south). `center` is on the floor; `size` is the footprint
-- (X, height, Z). It covers X 34..46, Z 3..13: clear of the R2-GP3 walker line
-- (z ~1-2) and the PE1-PE2 promenade (x = 48), with Life's two dancers on it.
Layout.DanceStage = {
	center = Vector3.new(40, 0, 8),
	size = Vector3.new(12, 1.2, 10),
}

-- Open ground left free for the Decor layer (trees, lamps, benches, props).
-- Rectangles are { minX, maxX, minZ, maxZ } on the ground; all are clear of
-- roads, buildings, the stadium, the gym and the camera shots' main sightlines.
Layout.DecorSpaces = {
	PlazaSouthWest = { -62, -20, 36, 62 }, -- plaza floor (Y 0.2) between spawn and the west edge
	PlazaSouthEast = { 20, 62, 36, 62 },
	PlazaWest = { -58, -36, -30, 30 }, -- market row along the west edge
	PlazaEastNorth = { 30, 62, -40, -10 }, -- between the gym path and the stadium end
	StreetVergeNorth = { -378, 378, 65.5, 69.5 }, -- grass strip between the plaza and the north sidewalk
	FrontYards = { -120, 120, 90.5, 92 }, -- south sidewalk to the south row; skip each front path (X = -105..105 step 30, 4 wide)
	WestLawn = { -100, -68, -38, 64 }, -- grass west of the plaza; keep the FerrisReveal sightline below clear
	GymPathNorth = { 68, 118, -38, -9 }, -- lawns either side of the gym path
	GymPathSouth = { 68, 118, 9, 38 },
	BehindStadium = { -60, 60, -135, -100 }, -- behind the giant screen, in front of the skyline
}

-- Camera sightlines (on the ground, X/Z) that tall props should stay out of,
-- so the CameraRig shots keep framing their subjects. `width` is the full width.
Layout.ShotSightlines = {
	FerrisReveal = { from = Vector3.new(-60, 0, 12), to = Vector3.new(-108, 0, -42), width = 14 },
	PlazaWide = { from = Vector3.new(0, 0, 78), to = Vector3.new(0, 0, -40), width = 8 },
	StadiumPan = { from = Vector3.new(0, 0, -44), to = Vector3.new(0, 0, -70), width = 44 },
	TwoShot = { from = Vector3.new(0.5, 0, -18), to = Vector3.new(0.5, 0, -36), width = 16 },
}

-- NPC spots. `pos` is on the floor; `lookAt` is the point they face.
Layout.NPC = {
	Blokko = { pos = Vector3.new(-12, 0, 20), lookAt = Vector3.new(0, 0, 32) },
	MaxShine = { pos = Vector3.new(-5, 0, -36), lookAt = Vector3.new(4, 0, -22) },
	Gloom = { pos = Vector3.new(6, 0, -34), lookAt = Vector3.new(-6, 0, -22) },
	Kai = { pos = Vector3.new(160, 0, 8), lookAt = Vector3.new(135, 0, 4) },
}

-- Shared colour palette. Bright, clean, blocky.
Layout.Colors = {
	Grass = Color3.fromRGB(106, 190, 92),
	Paving = Color3.fromRGB(232, 226, 214),
	PavingStripe = Color3.fromRGB(86, 148, 230),
	Concrete = Color3.fromRGB(196, 196, 204),
	Gold = Color3.fromRGB(255, 196, 46),
	Royal = Color3.fromRGB(45, 110, 220),
	Red = Color3.fromRGB(222, 64, 64),
	White = Color3.fromRGB(248, 248, 248),
	Dark = Color3.fromRGB(40, 42, 54),
	Wood = Color3.fromRGB(214, 168, 108),
	Trunk = Color3.fromRGB(120, 82, 52),
	Leaf = Color3.fromRGB(70, 170, 80),
	Water = Color3.fromRGB(90, 190, 240),
	-- Skin tones: peach / warm, never yellow.
	SkinPeach = Color3.fromRGB(236, 188, 152),
	SkinPale = Color3.fromRGB(230, 196, 176),
	SkinWarm = Color3.fromRGB(204, 146, 110),
}

-- Returns the floor-level CFrame an NPC stands at (rotated to face its lookAt point).
function Layout.npcFloorCFrame(id: string): CFrame
	local spot = Layout.NPC[id]
	local pos = Vector3.new(spot.pos.X, Layout.FLOOR_Y, spot.pos.Z)
	local look = Vector3.new(spot.lookAt.X, Layout.FLOOR_Y, spot.lookAt.Z)
	return CFrame.lookAt(pos, look)
end

return Layout
