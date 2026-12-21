--[[
	QuestSpots
	----------
	ONE table of every Glow Quests position: the Cheer Star spawn points,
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

-- How far behind a bleacher row's middle its spots sit. The seats (and the
-- seated fans) are on the FRONT half of each step, so the back half is free.
local STADIUM_BACK = 0.8

-- A point on top of a stadium bleacher row (row 0 is the front row).
-- `angle` is in degrees; 0 is straight north from the stadium's centre.
local function stadiumRow(angle: number, row: number, lift: number): Vector3
	local st = Layout.Stadium
	local a = math.rad(angle)
	local dir = Vector3.new(math.sin(a), 0, -math.cos(a))
	local radius = st.innerRadius + st.rowDepth * (row + 0.5) + STADIUM_BACK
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

-- Top of the school gym's flat roof (WorldBuilder: roof at h, RoofTop top at h + 2.1).
local GYM_ROOF = Layout.Gym.size.Y + 2.1

---------------------------------------------------------------------------
-- Cheer Stars. Index = star id; never reorder, only edit or append.
-- 1-20 are the originals; 21-27 are the city pass's hidden clusters.
---------------------------------------------------------------------------
QuestSpots.stars = {
	-- Town plaza
	floorAt(-22, 30, STAR_LIFT), -- on the photo spot's "stand here" marker (was inside the statue at -30)
	floorAt(30, -20, STAR_LIFT),
	floorAt(-32, -18, STAR_LIFT), -- was (-40, -15): inside the SUNNY FRUIT stall's counter
	floorAt(0, -50, STAR_LIFT),
	floorAt(43, 31, STAR_LIFT), -- was (40, 42): inside the HERO HATS stall
	floorAt(-50, 50, STAR_LIFT),
	floorAt(14, -6, STAR_LIFT),
	floorAt(-22, -32, STAR_LIFT),
	-- Up on the stadium bleachers
	stadiumRow(-25, 3, STAR_LIFT + 0.8), -- a bit higher: clear of the seated fans' heads
	stadiumRow(30, 5, STAR_LIFT + 0.8),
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
	-- Hidden cluster on the gym roof, far (north-east) corner. Reached by the
	-- Rooftop Run obby (src/server/city/RooftopRun.luau).
	Vector3.new(195, GYM_ROOF + STAR_LIFT, -22),
	Vector3.new(199.5, GYM_ROOF + STAR_LIFT, -18),
	Vector3.new(199.5, GYM_ROOF + STAR_LIFT, -26),
	Vector3.new(190.5, GYM_ROOF + STAR_LIFT, -18),
	Vector3.new(190.5, GYM_ROOF + STAR_LIFT, -26),
	-- On the bounce-only cloud in the Play Park (src/server/city/PlayPark.luau,
	-- cloud top at Y 12.5).
	Vector3.new(-129, 12.5 + STAR_LIFT, 49),
	Vector3.new(-125, 12.5 + STAR_LIFT, 49),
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
