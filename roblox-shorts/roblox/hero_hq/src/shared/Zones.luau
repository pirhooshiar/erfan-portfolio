--[[
	Zones
	-----
	The named areas of Brightville, for the "Places" travel menu, the zone
	banner that pops up when you walk into an area, and the agents that build
	each new district (each district builds only inside its own `rect`).

	rect   = { minX, maxX, minZ, maxZ } on the ground (Y = 0 is the grass top).
	spot   = where the travel menu drops you (on the ground, clear of parts);
	         TravelService adds a small random offset so friends don't stack.
	face   = the point you look at after travelling.
	color  = the zone's accent colour (banner, map pin, signs).
	order  = order in the Places menu.

	New districts (Dec 21, 2026):
	  * Boardwalk     - south of Main Street: a town square, shops you can walk
	                    into, a lake with a pier          (src/server/boardwalk/)
	  * StarlightHill - east of the gym: an observatory, campfire and the
	                    night lantern show                  (src/server/landmarks/)
	  * GameGrove     - west of the play park: mini-games   (src/server/minigames/)

	City Life (Dec 21, later; inspired by how big city-roleplay hangouts work,
	nothing copied):
	  * HeroStreet    - job buildings you can walk into      (src/server/cityrp/)
	  * CarLot        - free cars to drive                    (src/server/vehicles/)
	  * MapleLane     - houses you can move into              (src/server/homes/)
	  * street life along Main Street (lights, stops, props)  (src/server/streetlife/)
	  * SplashIslands - islands, bridges, a ship, treasure    (src/server/islands/)
]]

local Zones = {}

export type Zone = {
	id: string,
	name: string,
	blurb: string,
	rect: { number },
	spot: Vector3,
	face: Vector3,
	color: Color3,
	order: number,
}

Zones.list = {
	{
		id = "Plaza",
		name = "Town Plaza",
		blurb = "Fountain, dance stage and the code kiosk",
		rect = { -70, 70, -60, 65 },
		spot = Vector3.new(0, 0.2, 30),
		face = Vector3.new(0, 0.2, 0),
		color = Color3.fromRGB(255, 196, 46),
		order = 1,
	},
	{
		id = "Boardwalk",
		name = "Sunny Boardwalk",
		blurb = "Shops, snacks, seats and the lake pier",
		rect = { -160, 160, 114, 300 },
		spot = Vector3.new(0, 0.2, 124),
		face = Vector3.new(0, 0.2, 200),
		color = Color3.fromRGB(255, 120, 90),
		order = 2,
	},
	{
		id = "GameGrove",
		name = "Game Grove",
		blurb = "Mini-games for Glow",
		rect = { -370, -200, -175, 55 },
		spot = Vector3.new(-212, 0.2, -20),
		face = Vector3.new(-260, 0.2, -20),
		color = Color3.fromRGB(120, 210, 90),
		order = 3,
	},
	{
		id = "HeroStreet",
		name = "Hero Street",
		blurb = "Fire station, clinic, market and more jobs",
		rect = { 220, 370, 95, 300 },
		spot = Vector3.new(232, 0.2, 104),
		face = Vector3.new(290, 0.2, 180),
		color = Color3.fromRGB(235, 70, 60),
		order = 4,
	},
	{
		id = "CarLot",
		name = "Car Lot",
		blurb = "Grab a free car and drive around town",
		rect = { 162, 215, 95, 150 },
		spot = Vector3.new(188, 0.2, 100),
		face = Vector3.new(188, 0.2, 130),
		color = Color3.fromRGB(70, 160, 240),
		order = 5,
	},
	{
		id = "MapleLane",
		name = "Maple Lane",
		blurb = "Move into a house and make it yours",
		rect = { -370, -170, 95, 300 },
		spot = Vector3.new(-180, 0.2, 104),
		face = Vector3.new(-260, 0.2, 180),
		color = Color3.fromRGB(240, 160, 200),
		order = 6,
	},
	{
		id = "SplashIslands",
		name = "Splash Islands",
		blurb = "Hop between islands, climb the ship, find treasure",
		rect = { -370, -200, -380, -185 },
		spot = Vector3.new(-215, 0.2, -195),
		face = Vector3.new(-280, 0.2, -280),
		color = Color3.fromRGB(40, 200, 200),
		order = 7,
	},
	{
		id = "Gym",
		name = "School Gym",
		blurb = "Shoot hoops and climb the rooftop run",
		rect = { 116, 210, -32, 32 },
		spot = Vector3.new(112, 0.2, 0),
		face = Vector3.new(140, 0.2, 0),
		color = Color3.fromRGB(45, 110, 220),
		order = 8,
	},
	{
		id = "StarlightHill",
		name = "Starlight Hill",
		blurb = "Telescope, campfire and night lanterns",
		rect = { 220, 370, -175, -30 },
		spot = Vector3.new(232, 0.2, -45),
		face = Vector3.new(290, 0.2, -100),
		color = Color3.fromRGB(150, 120, 255),
		order = 9,
	},
	{
		id = "HeroPark",
		name = "Hero Park",
		blurb = "Training course, pond, cave and lookout",
		rect = { -190, 190, -440, -100 },
		spot = Vector3.new(0, 0.2, -105),
		face = Vector3.new(0, 0.2, -160),
		color = Color3.fromRGB(70, 190, 120),
		order = 10,
	},
	{
		id = "PlayPark",
		name = "Bounce Park",
		blurb = "Trampolines and the bounce cloud",
		rect = { -155, -110, 5, 60 },
		spot = Vector3.new(-105, 0.2, 30),
		face = Vector3.new(-130, 0.2, 30),
		color = Color3.fromRGB(90, 200, 240),
		order = 11,
	},
} :: { Zone }

Zones.byId = {} :: { [string]: Zone }
for _, z in Zones.list do
	Zones.byId[z.id] = z
end

-- The zone that contains the ground point (x, z), or nil. Later entries in
-- the list win on overlap, except the Plaza which is checked last.
function Zones.at(x: number, z: number): Zone?
	local plaza = nil
	for i = #Zones.list, 1, -1 do
		local zone = Zones.list[i]
		local r = zone.rect
		if x >= r[1] and x <= r[2] and z >= r[3] and z <= r[4] then
			if zone.id == "Plaza" then
				plaza = zone
			else
				return zone
			end
		end
	end
	return plaza
end

return Zones
