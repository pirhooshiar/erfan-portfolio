--[[
	QuestSpots
	----------
	ONE table of every Glow Quests position: the 20 Cheer Star spawn points,
	the quest pickup spots, and the hidden collectibles.

	Both the server (range checks) and the client (drawing) read this file, so
	moving a spot here moves it everywhere.

	NOTE FOR THE LEAD: these positions are worked out from the CURRENT Layout
	values (read-only). Brightville is being redesigned, so after the new town
	lands, walk around in Play and nudge any spot that ends up inside a wall,
	a building or a tree. Every spot is a world position of the thing's centre.
]]

local Layout = require(script.Parent.Layout)

local QuestSpots = {}

local FLOOR = Layout.FLOOR_Y
local STAR_LIFT = 2.6 -- stars float at about chest height
local ITEM_LIFT = 1.2 -- quest items sit just above the surface

-- A point on the floor at (x, z), lifted by `lift`.
local function floorAt(x: number, z: number, lift: number): Vector3
	return Vector3.new(x, FLOOR + lift, z)
end

-- A point on top of a stadium bleacher row (row 0 is the front row).
-- `angle` is in degrees; 0 is straight north from the stadium's centre.
local function stadiumRow(angle: number, row: number, lift: number): Vector3
	local st = Layout.Stadium
	local a = math.rad(angle)
	local dir = Vector3.new(math.sin(a), 0, -math.cos(a))
	local radius = st.innerRadius + st.rowDepth * (row + 0.5)
	local pos = st.center + dir * radius
	return Vector3.new(pos.X, st.rowRise * (row + 1) + lift, pos.Z)
end

-- A point relative to the gym's centre.
local function gym(dx: number, y: number, dz: number): Vector3
	local c = Layout.Gym.center
	return Vector3.new(c.X + dx, FLOOR + y, c.Z + dz)
end

-- A point relative to the Ferris wheel's base (on the ground).
local function ferris(dx: number, dz: number, lift: number): Vector3
	local c = Layout.Ferris.center
	return Vector3.new(c.X + dx, FLOOR + lift, c.Z + dz)
end

local rope = Layout.Gym.rope
local path = Layout.Path
local stadium = Layout.Stadium

---------------------------------------------------------------------------
-- Cheer Stars (exactly 20). Index = star id; never reorder, only edit.
---------------------------------------------------------------------------
QuestSpots.stars = {
	-- Town plaza
	floorAt(-30, 30, STAR_LIFT),
	floorAt(30, -20, STAR_LIFT),
	floorAt(-40, -15, STAR_LIFT),
	floorAt(0, -50, STAR_LIFT),
	floorAt(40, 42, STAR_LIFT),
	floorAt(-50, 50, STAR_LIFT),
	floorAt(14, -6, STAR_LIFT),
	floorAt(-22, -32, STAR_LIFT),
	-- Up on the stadium bleachers
	stadiumRow(-25, 3, STAR_LIFT),
	stadiumRow(30, 5, STAR_LIFT),
	-- Along the path to the gym
	floorAt(path.from.X + 15, path.from.Z, STAR_LIFT),
	floorAt(path.from.X + 35, path.from.Z, STAR_LIFT),
	floorAt(path.to.X - 6, path.to.Z + 4, STAR_LIFT),
	-- Inside the school gym
	gym(-25, STAR_LIFT, -8),
	gym(7, 1.6 * 3 + STAR_LIFT, -20.5), -- on the gym bleachers (row 3)
	Vector3.new(rope.X, FLOOR + 15, rope.Z + 1.5), -- halfway up the climbing rope
	gym(31, STAR_LIFT, 18),
	gym(-15, STAR_LIFT, 20),
	-- By the Ferris wheel
	ferris(17, 15, STAR_LIFT),
	ferris(-16, 15, STAR_LIFT),
} :: { Vector3 }

---------------------------------------------------------------------------
-- Quest pickups, in order (the player always sees only the next one).
-- Keys are quest ids from Quests.luau.
---------------------------------------------------------------------------
QuestSpots.items = {
	-- Kai: 5 foam fingers around the stadium.
	KaiFingers = {
		floorAt(-24, -58, ITEM_LIFT),
		stadiumRow(-40, 1, ITEM_LIFT),
		stadiumRow(-8, 4, ITEM_LIFT),
		stadiumRow(20, 2, ITEM_LIFT),
		stadiumRow(45, 6, ITEM_LIFT),
	},
	-- Gloom: 3 loose bolts around the Ferris wheel's feet.
	GloomBolts = {
		ferris(-16, 8, 0.4),
		ferris(16, -8, 0.4),
		ferris(6, 3, 1.4), -- on the boarding platform
	},
	-- Max Shine: stand in front of the giant screen (a glowing ring on the plaza).
	MaxScreen = {
		floorAt(Layout.Screen.position.X, stadium.center.Z - stadium.innerRadius + 10, 0.2),
	},
	-- Example quest chapter (unlocked only by a code): Max's 3 hidden click-buttons.
	MaxClick = {
		gym(-37, ITEM_LIFT, -2),
		floorAt(58, -50, ITEM_LIFT),
		floorAt(-58, 38, ITEM_LIFT),
	},
} :: { [string]: { Vector3 } }

-- How close (studs) the player must be to the visit-spot quests.
QuestSpots.VISIT_RADIUS = 9

---------------------------------------------------------------------------
-- Hidden collectibles (one-time +20 Glow each). No marker; players find them.
---------------------------------------------------------------------------
QuestSpots.secrets = {
	-- A gray star sticker on the back (+Z side) of the welcome sign by the spawn.
	-- The client draws it facing +Z.
	GrayStar = {
		position = Vector3.new(6, FLOOR + 5, 52.4),
		name = "Gray Star Sticker",
	},
	-- A loose Ferris bolt that rolled behind the wheel.
	LooseBolt = {
		position = ferris(3, -15, 0.4),
		name = "Loose Ferris Bolt",
	},
} :: { [string]: { position: Vector3, name: string } }

QuestSpots.SECRET_ORDER = { "GrayStar", "LooseBolt" }

return QuestSpots
