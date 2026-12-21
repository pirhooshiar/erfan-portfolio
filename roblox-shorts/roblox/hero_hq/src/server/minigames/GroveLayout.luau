--[[
	GroveLayout
	-----------
	Every position in Game Grove (Zones "GameGrove": X -370..-200, Z -175..55).
	Rects are { minX, maxX, minZ, maxZ } on the ground (grass top Y = 0).

	Map (north = -Z is up):

	    Z -150  +---------+
	            |  HEDGE  |     +-------- pond --------+
	            |  MAZE   |     | island  pads    dock |=| NorthWalk
	    Z  -96  +--+  +---+     +----------------------+ |
	               |MazeWalk                             |
	    Z  -66  ===+=========== CrossWalk ===============+
	                        [scoreboard]                 |
	    Z  -45        +---- Color Rush floor ----+deck   |
	                  |                          |ramp> PLAZA  (travel spot -212,-20)
	    Z    5        +--------------------------+       |  ARCH = EastPath => X -150
	                        [bleachers]
	    X  -362         -297                   -248  -236   -200

	Keep Z < 35 west of X -250: the decorative hill there pokes out of the ground.
]]

local GroveLayout = {}

GroveLayout.ZONE = { -370, -200, -175, 55 }
GroveLayout.SPOT = Vector3.new(-212, 0.2, -20)
GroveLayout.WALK_TOP = 0.2

-- Paved walks (top at WALK_TOP). They only touch edge to edge, never overlap.
GroveLayout.Walks = {
	EastPath = { -200, -150, -5, 5 }, -- from the play park / Ferris lawn into the Grove
	Plaza = { -236, -200, -40, 8 },
	NorthWalk = { -226, -216, -110, -40 },
	CrossWalk = { -339, -226, -70, -62 },
	MazeWalk = { -339, -331, -95.5, -70 },
}

GroveLayout.Arch = { x = -202, halfSpan = 7.5, height = 16 }

-- Color Rush: a 7 x 7 floor of 7-stud tiles, raised 7 studs over a soft pad.
GroveLayout.Rush = {
	x0 = -297,
	z0 = -44.5,
	tile = 7,
	count = 7,
	top = 7, -- floor top Y
	thickness = 0.8,
	deck = { -248, -240, -36, -4 }, -- lobby deck, same height as the floor
	ramp = { -240, -226, -24, -16 }, -- rises to the west, from the plaza to the deck
	board = { x = -272.5, z = -52, width = 27, y0 = 11, y1 = 23 },
	bleachers = { x0 = -293, x1 = -253, z0 = 10, rows = 3, depth = 3, rise = 1.5 },
}
local R = GroveLayout.Rush
GroveLayout.Rush.rect = { R.x0, R.x0 + R.tile * R.count, R.z0, R.z0 + R.tile * R.count }

-- Lily-pad Hop: hop from the dock across the pond to the island.
GroveLayout.Hop = {
	pond = { -300, -236, -125, -85 }, -- water, top Y 0.5
	waterTop = 0.5,
	dock = { -236, -226, -110, -100 }, -- top Y 1.5
	dockTop = 1.5,
	island = { -298, -290, -110, -100 }, -- top Y 3
	islandTop = 3,
	padTop = 3,
	-- { x, z, diameter }
	pads = {
		{ -241, -103, 5 },
		{ -248, -108, 5 },
		{ -255, -103, 5 },
		{ -262, -97, 4.6 },
		{ -269, -101, 4.6 },
		{ -276, -107, 4.2 },
		{ -283, -104, 4.6 },
	},
	-- A root lower than this over the water means feet in the water (pads put it near Y 6).
	splashY = 4.4,
}

-- Hedge maze: 9 x 9 cells of 6 studs, a clearing with the trophy in the middle.
GroveLayout.Maze = {
	x0 = -362,
	z0 = -150,
	cell = 6,
	cols = 9,
	rows = 9,
	seed = 142542, -- picked for a 23-cell route from the gate to the trophy
	wallHeight = 9,
	entranceCol = 5, -- gap in the south wall
	clearing = { c0 = 4, c1 = 6, r0 = 4, r1 = 6 },
}
local M = GroveLayout.Maze
GroveLayout.Maze.rect = { M.x0, M.x0 + M.cell * M.cols, M.z0, M.z0 + M.cell * M.rows }
GroveLayout.Maze.trophy = Vector3.new(M.x0 + M.cell * 4.5, 0.2, M.z0 + M.cell * 4.5)

function GroveLayout.inRect(rect: { number }, x: number, z: number, margin: number?): boolean
	local m = margin or 0
	return x >= rect[1] - m and x <= rect[2] + m and z >= rect[3] - m and z <= rect[4] + m
end

return GroveLayout
