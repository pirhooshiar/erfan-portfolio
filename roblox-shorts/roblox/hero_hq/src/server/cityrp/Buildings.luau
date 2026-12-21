--[[
	Buildings (Hero Street)
	-----------------------
	The walk-in job buildings on the east side of Hero Street, all facing the
	street (west, -X):

	  * Sunny Corner Market   X 260..300, Z  98..132 (doors west + north)
	  * Hero Clinic           X 260..300, Z 142..182 (door west)
	  * Sparky Fire Station   X 260..312, Z 198..248 (garage + door west,
	                          upstairs lounge, slide pole, truck, lockers, bell)
	  * Job Center kiosk      X 223..234, Z 114..126 (west side of the street)

	Floors top out at y 0.4, door gaps are 6-20 studs wide, ceilings 11+ studs.
	Interactive bits carry a ProximityPrompt with attribute "HeroStreetAction";
	CityRP.init wires them up.
]]

local CityParts = require(script.Parent.Parent.city.CityParts)
local Kit = require(script.Parent.Kit)
local JobHats = require(script.Parent.JobHats)

local K = Kit.Colors
local B = Kit.box
local TRIM = Kit.trim()
local NONE: CityParts.Options = { canCollide = false }

local Buildings = {}

local function action(part: BasePart, verb: string, object: string, id: string, distance: number?)
	local pp = Kit.prompt(part, verb, object, distance)
	pp:SetAttribute("HeroStreetAction", id)
	return pp
end

local function shell(
	m: Instance,
	x0: number,
	x1: number,
	z0: number,
	z1: number,
	h: number,
	wallColor: Color3,
	roofColor: Color3,
	floorColor: Color3,
	doors: { W: { Kit.Door }?, N: { Kit.Door }? }
)
	B(m, "Floor", x0 + 1, x1 - 1, 0, 0.4, z0 + 1, z1 - 1, floorColor)
	Kit.wall(m, "WallW", true, x0, x0 + 1, z0, z1, h, wallColor, doors.W)
	Kit.wall(m, "WallE", true, x1 - 1, x1, z0, z1, h, wallColor)
	Kit.wall(m, "WallN", false, z0, z0 + 1, x0 + 1, x1 - 1, h, wallColor, doors.N)
	Kit.wall(m, "WallS", false, z1 - 1, z1, x0 + 1, x1 - 1, h, wallColor)
	B(m, "Roof", x0 - 0.5, x1 + 0.5, h, h + 1, z0 - 0.5, z1 + 0.5, roofColor)
end

---------------------------------------------------------------------------
-- Sunny Corner Market
---------------------------------------------------------------------------

local GOODS = { K.Red, K.Orange, K.Butter, K.Lime, K.Sky, K.Pink, K.Purple, K.Mint, K.Royal }

function Buildings.market(root: Instance)
	local m = Kit.model(root, "CornerMarket")
	local wall = Color3.fromRGB(255, 214, 150)
	shell(m, 260, 300, 98, 132, 12, wall, K.Lime, K.Paving, {
		W = { { c = 115, w = 8, h = 8 } },
		N = { { c = 280, w = 8, h = 8 } },
	})
	-- Paths from the sidewalks to both doors.
	B(m, "Path", 256, 260, 0, 0.4, 111, 119, K.Paving)
	B(m, "Path", 276, 284, 0, 0.4, 90, 98, K.Paving)
	-- Awnings, signs, windows, door lights.
	B(m, "Awning", 257.5, 260, 8.6, 9, 110, 120, K.Lime, TRIM)
	B(m, "Awning", 275, 285, 8.6, 9, 95.5, 98, K.Lime, TRIM)
	Kit.signBoard(
		m,
		"Sign",
		259.7,
		260,
		9.4,
		11.6,
		103,
		127,
		Enum.NormalId.Left,
		"Sunny Corner Market",
		K.White,
		K.Orange
	)
	Kit.signBoard(
		m,
		"Sign",
		263,
		297,
		9.4,
		11.6,
		97.7,
		98,
		Enum.NormalId.Front,
		"Sunny Corner Market",
		K.White,
		K.Orange
	)
	Kit.window(m, "W", 260, 101, 108, 3, 7)
	Kit.window(m, "W", 260, 122, 129, 3, 7)
	Kit.window(m, "N", 98, 263, 274, 3, 7)
	Kit.window(m, "N", 98, 286, 297, 3, 7)
	Kit.wallLight(m, 259.6, 260, 6, 108.8, 109.6)
	for _, x in { 270, 290 } do
		for _, z in { 108, 122 } do
			Kit.ceilingLight(m, x, z, 12)
		end
	end

	-- Shelves: a base, a back panel, two boards per side and rows of goods.
	local gi = 0
	for _, c in { 277, 284.5, 292 } do
		local s = Kit.model(m, "Shelf")
		B(s, "ShelfBase", c - 1, c + 1, 0.4, 1.4, 106, 126, K.White)
		B(s, "ShelfBack", c - 0.15, c + 0.15, 1.4, 7.4, 106, 126, K.White)
		for _, side in { -1, 1 } do
			local a0, a1 = if side < 0 then c - 1 else c + 0.15, if side < 0 then c - 0.15 else c + 1
			B(s, "ShelfBoard", a0, a1, 3.6, 3.9, 106, 126, K.White)
			B(s, "ShelfBoard", a0, a1, 5.8, 6.1, 106, 126, K.White)
			local g0, g1 = if side < 0 then c - 0.95 else c + 0.25, if side < 0 then c - 0.25 else c + 0.95
			for _, base in { 1.4, 3.9, 6.1 } do
				for i = 0, 2 do
					gi += 1
					local hgt = 0.9 + (gi % 3) * 0.2
					local z0 = 106.6 + i * 6.4
					B(s, "Goods", g0, g1, base, base + hgt, z0, z0 + 5.6, GOODS[gi % #GOODS + 1], TRIM)
				end
			end
		end
	end

	-- Checkout counter with a register you can "scan" at.
	local co = Kit.model(m, "Checkout")
	B(co, "Counter", 264, 272, 0.4, 3.6, 124, 126.5, K.Sky)
	B(co, "CounterTop", 263.8, 272.2, 3.6, 3.8, 123.8, 126.7, K.White)
	B(co, "Belt", 268, 271.6, 3.8, 3.9, 124.2, 126.2, K.Dark, TRIM)
	B(co, "Register", 264.6, 267.4, 3.8, 4.8, 124.4, 126.2, K.Steel)
	local screen =
		Kit.signBoard(co, "RegisterScreen", 265, 267, 4.8, 6, 125.2, 125.4, Enum.NormalId.Front, "Hi!", K.Dark, K.Lime)
	action(screen, "Scan", "Checkout", "checkout", 8)
	Kit.signBoard(co, "PaySign", 266, 271, 1.2, 3, 123.8, 124, Enum.NormalId.Front, "Pay Here", K.White, K.Royal)
	Kit.chair(co, 268, 0.4, 128.6, 0, K.Orange)

	-- Shopping carts (you can sit in the basket).
	for i, z in { 101.5, 104.5, 107.5 } do
		local cart = Kit.model(m, "ShoppingCart")
		local col = GOODS[i * 2]
		B(cart, "WheelBar", 263.3, 263.8, 0.4, 0.9, z - 1, z + 1, K.Dark)
		B(cart, "WheelBar", 265.2, 265.7, 0.4, 0.9, z - 1, z + 1, K.Dark)
		B(cart, "CartBase", 263, 266, 0.9, 1.4, z - 1, z + 1, K.Silver)
		CityParts.part(
			cart,
			"CartBasket",
			Vector3.new(2, 1.6, 3),
			CFrame.new(264.5, 2.2, z) * CFrame.Angles(0, math.rad(90), 0),
			col,
			{ className = "Seat" }
		)
		B(cart, "CartHandle", 266, 266.4, 2.8, 3.6, z - 1, z + 1, K.Silver, TRIM)
	end

	-- A cooler along the back wall.
	B(m, "Cooler", 278, 296, 0.4, 8, 129.5, 131, K.White)
	local glass = CityParts.trim(Enum.Material.Glass)
	glass.transparency = 0.3
	B(m, "CoolerGlass", 278.5, 295.5, 1.4, 7.4, 129.3, 129.5, K.Glass, glass)
	Kit.signBoard(m, "CoolerSign", 280, 294, 8.6, 10.2, 130.8, 131, Enum.NormalId.Front, "Cool Treats", K.Sky, K.White)
end

---------------------------------------------------------------------------
-- Hero Clinic
---------------------------------------------------------------------------

function Buildings.clinic(root: Instance)
	local m = Kit.model(root, "HeroClinic")
	shell(m, 260, 300, 142, 182, 12, K.White, K.Mint, K.MintSoft, {
		W = { { c = 162, w = 8, h = 8 } },
	})
	B(m, "Path", 256, 260, 0, 0.4, 158, 166, K.Paving)
	B(m, "Awning", 257.5, 260, 8.4, 8.8, 157, 167, K.Mint, TRIM)
	Kit.signBoard(m, "Sign", 259.7, 260, 9.2, 11.6, 150, 174, Enum.NormalId.Left, "Hero Clinic ♥", K.Mint, K.White)
	B(m, "Stripe", 259.8, 260, 3, 3.4, 142, 157, K.Mint, TRIM)
	B(m, "Stripe", 259.8, 260, 3, 3.4, 167, 182, K.Mint, TRIM)
	Kit.window(m, "W", 260, 145, 153, 4, 7.5, K.Mint)
	Kit.window(m, "W", 260, 171, 179, 4, 7.5, K.Mint)
	Kit.window(m, "N", 142, 265, 275, 4, 7.5, K.Mint)
	Kit.window(m, "N", 142, 285, 295, 4, 7.5, K.Mint)
	Kit.window(m, "S", 182, 265, 275, 4, 7.5, K.Mint)
	Kit.window(m, "S", 182, 285, 295, 4, 7.5, K.Mint)
	Kit.wallLight(m, 259.6, 260, 6, 155.8, 156.6)
	Kit.ceilingLight(m, 270, 152, 12)
	Kit.ceilingLight(m, 270, 172, 12)
	Kit.ceilingLight(m, 291, 149, 12)
	Kit.ceilingLight(m, 291, 175, 12)

	-- Front desk with a little screen and a chair behind it.
	local desk = Kit.model(m, "FrontDesk")
	B(desk, "Desk", 265, 275, 0.4, 3.6, 172, 174, K.White)
	B(desk, "DeskTop", 264.8, 275.2, 3.6, 3.8, 171.8, 174.2, K.Mint)
	B(desk, "DeskScreen", 269, 271, 3.8, 5.4, 173.3, 173.6, K.Dark)
	Kit.signBoard(
		desk,
		"DeskSign",
		266.5,
		273.5,
		1.2,
		3,
		171.6,
		171.8,
		Enum.NormalId.Front,
		"Front Desk",
		K.Mint,
		K.White
	)
	Kit.chair(desk, 270, 0.4, 176.5, 0, K.Mint)

	-- Waiting chairs and a plant.
	local wait = Kit.model(m, "Waiting")
	for _, x in { 264, 267, 270, 273 } do
		Kit.chair(wait, x, 0.4, 145, math.pi, K.Sky)
	end
	B(wait, "SideTable", 276, 278, 0.4, 2.4, 144, 146, K.Wood)
	Kit.pillar(wait, "PlantPot", 1.2, 1, 277, 2.4, 145, K.Orange)
	CityParts.part(
		wait,
		"PlantLeaves",
		Vector3.one * 1.8,
		CFrame.new(277, 4.2, 145),
		K.Leaf,
		{ shape = Enum.PartType.Ball, canCollide = false }
	)

	-- Three check-up beds (Seats) with a heart monitor each.
	for i, z in { 149, 162, 175 } do
		local bed = Kit.model(m, "CheckupBed")
		B(bed, "BedFrame", 287, 297, 0.4, 1.8, z - 2, z + 2, K.White)
		CityParts.part(
			bed,
			"Mattress",
			Vector3.new(3.6, 0.6, 9.6),
			CFrame.new(292, 2.1, z) * CFrame.Angles(0, math.rad(90), 0),
			K.MintSoft,
			{ className = "Seat" }
		)
		B(bed, "Pillow", 295, 296.6, 2.4, 2.9, z - 1.3, z + 1.3, K.White)
		B(bed, "Headboard", 297, 297.6, 0.4, 4.5, z - 2, z + 2, K.Mint)
		B(bed, "MonitorPole", 297.8, 298.2, 0.4, 5, z + 2.6, z + 3, K.Silver)
		local screen = Kit.signBoard(
			bed,
			"Monitor",
			297.6,
			298.4,
			5,
			6.6,
			z + 2,
			z + 3.6,
			Enum.NormalId.Left,
			"♥",
			K.Dark,
			K.Pink
		)
		action(screen, "Check-up", "Bed " .. i, "checkup", 10)
	end
	for _, z in { 155.5, 168.5 } do
		local opts = { transparency = 0.15 }
		B(m, "Curtain", 287, 298, 0.4, 7.4, z - 0.15, z + 0.15, K.Mint, opts)
	end
end

---------------------------------------------------------------------------
-- Sparky Fire Station
---------------------------------------------------------------------------

local function fireTruck(parent: Instance)
	local t = Kit.model(parent, "FireTruck")
	-- Wheels (axis along Z).
	for _, x in { 267.5, 278, 282 } do
		for _, z in { 212.45, 219.55 } do
			CityParts.part(
				t,
				"Wheel",
				Vector3.new(0.9, 3, 3),
				CFrame.new(x, 1.9, z) * CFrame.Angles(0, math.rad(90), 0),
				K.Dark,
				{ shape = Enum.PartType.Cylinder }
			)
		end
	end
	B(t, "Chassis", 263.5, 286, 2.4, 3.4, 213.2, 218.8, K.Steel)
	-- Cab (open sides so you can climb in).
	B(t, "Hood", 263, 265.5, 3.4, 5.6, 212, 220, K.Red)
	B(t, "Bumper", 262.5, 263, 2.4, 3.6, 212, 220, K.Silver)
	B(t, "Headlight", 262.9, 263, 4.2, 4.9, 212.6, 213.6, K.Butter, TRIM)
	B(t, "Headlight", 262.9, 263, 4.2, 4.9, 218.4, 219.4, K.Butter, TRIM)
	local glass = CityParts.trim(Enum.Material.Glass)
	glass.transparency = 0.4
	B(t, "Windshield", 265.3, 265.5, 5.6, 8.4, 212.6, 219.4, K.Glass, glass)
	B(t, "CabPillar", 265.3, 265.8, 5.6, 8.4, 212, 212.6, K.Red)
	B(t, "CabPillar", 265.3, 265.8, 5.6, 8.4, 219.4, 220, K.Red)
	B(t, "CabRoof", 265.3, 270, 8.4, 8.9, 212, 220, K.Red)
	B(t, "CabBack", 269.5, 270, 3.4, 8.4, 212, 220, K.Red)
	local dash = B(t, "Dashboard", 265.5, 266.5, 3.4, 5.2, 212.6, 219.4, K.Dark)
	CityParts.part(
		t,
		"SteeringWheel",
		Vector3.new(0.2, 1.4, 1.4),
		CFrame.new(266.8, 5.4, 217.5),
		K.Dark,
		{ shape = Enum.PartType.Cylinder, canCollide = false, castShadow = false }
	)
	local faceWest = CFrame.Angles(0, math.rad(90), 0)
	CityParts.part(t, "DriverSeat", Vector3.new(2, 1, 2), CFrame.new(268.2, 3.9, 217.5) * faceWest, K.Dark, {
		className = "Seat",
	})
	CityParts.part(t, "HelperSeat", Vector3.new(2, 1, 2), CFrame.new(268.2, 3.9, 214.5) * faceWest, K.Dark, {
		className = "Seat",
	})
	-- Light bar (flashes when the siren prompt is used; lights only, no sound).
	for i, z in { 213, 216 } do
		local bar = B(t, "LightBar", 266.5, 268.5, 8.9, 9.5, z, z + 3, if i == 1 then K.Red else K.White, TRIM)
		local light = Instance.new("PointLight")
		light.Name = "Flash"
		light.Color = if i == 1 then K.Red else K.White
		light.Range = 18
		light.Brightness = 2
		light.Shadows = false
		light.Enabled = false
		light.Parent = bar
	end
	action(dash, "Siren lights", "Fire Truck", "siren", 10)
	-- Body, stripes, ladder.
	local body = B(t, "Body", 270, 284, 3.4, 8.2, 212, 220, K.Red)
	CityParts.sign(body, Enum.NormalId.Front, "SPARKY RESCUE", K.White)
	CityParts.sign(body, Enum.NormalId.Back, "SPARKY RESCUE", K.White)
	B(t, "Stripe", 270, 284, 3.6, 4.1, 211.9, 212, K.White, TRIM)
	B(t, "Stripe", 270, 284, 3.6, 4.1, 220, 220.1, K.White, TRIM)
	for _, z in { 214, 217.6 } do
		B(t, "LadderRail", 271, 283.5, 8.2, 8.6, z, z + 0.4, K.Silver)
	end
	for _, x in { 272, 274.5, 277, 279.5, 282 } do
		B(t, "LadderRung", x - 0.15, x + 0.15, 8.25, 8.55, 214.4, 217.6, K.Silver, TRIM)
	end
	B(t, "TailLight", 284, 284.1, 6.5, 7.3, 212.3, 213, K.Red, TRIM)
	B(t, "TailLight", 284, 284.1, 6.5, 7.3, 219, 219.7, K.Red, TRIM)
	-- A ride-along seat on the back step, looking out the back.
	CityParts.part(
		t,
		"RideAlongSeat",
		Vector3.new(4, 1, 1.8),
		CFrame.new(285.1, 3.9, 216) * CFrame.Angles(0, math.rad(-90), 0),
		K.Dark,
		{ className = "Seat" }
	)
end

local function bell(parent: Instance)
	local b = Kit.model(parent, "Bell")
	B(b, "BellPost", 257.5, 258.1, 0, 8, 228, 228.6, K.Steel)
	B(b, "BellPost", 257.5, 258.1, 0, 8, 232.4, 233, K.Steel)
	B(b, "Crossbar", 257.5, 258.1, 8, 8.6, 228, 233, K.Steel)
	local swing = Kit.model(b, "Swing")
	B(swing, "Yoke", 257.5, 258.1, 7.3, 8, 230.2, 230.8, K.Steel)
	local body = Kit.pillar(swing, "BellBody", 2, 1.8, 257.8, 5.5, 230.5, K.Gold)
	Kit.disc(swing, "BellLip", 2.4, 0.3, 257.8, 5.8, 230.5, K.Gold, TRIM)
	action(body, "Ring", "Station Bell", "bell", 10)
end

function Buildings.fireStation(root: Instance)
	local m = Kit.model(root, "FireStation")
	shell(m, 260, 312, 198, 248, 24, K.Brick, K.BrickDark, K.Concrete, {
		W = { { c = 216, w = 20, h = 10 }, { c = 238, w = 6, h = 8 } },
	})
	B(m, "Apron", 256, 260, 0, 0.4, 206, 226, K.Concrete)
	B(m, "Path", 256, 260, 0, 0.4, 235, 241, K.Paving)
	-- Facade: white bands, garage header, sign, windows, lights.
	B(m, "Band", 259.8, 260, 11, 11.5, 198, 248, K.White, TRIM)
	B(m, "Band", 259.8, 260, 22.4, 22.9, 198, 248, K.White, TRIM)
	B(m, "GarageHeader", 259.8, 260, 10, 10.6, 206, 226, K.Gold, TRIM)
	Kit.signBoard(
		m,
		"Sign",
		259.6,
		260,
		12.4,
		15.8,
		205,
		227,
		Enum.NormalId.Left,
		"Sparky Fire Station",
		K.White,
		K.Red
	)
	for _, z in { { 200, 204 }, { 229, 234 }, { 242, 246 } } do
		Kit.window(m, "W", 260, z[1], z[2], 15.5, 20)
	end
	Kit.window(m, "E", 312, 205, 213, 15.5, 20)
	Kit.window(m, "E", 312, 233, 241, 15.5, 20)
	Kit.wallLight(m, 259.6, 260, 8, 204.4, 205.2)
	Kit.wallLight(m, 259.6, 260, 8, 226.8, 227.6)
	Kit.wallLight(m, 259.6, 260, 6, 242.2, 243)
	Kit.ceilingLight(m, 276, 207, 24)
	Kit.ceilingLight(m, 276, 230, 24)
	Kit.ceilingLight(m, 301, 212, 12)
	Kit.ceilingLight(m, 301, 236, 12)
	Kit.ceilingLight(m, 302, 207, 24)
	Kit.ceilingLight(m, 302, 236, 24)

	fireTruck(m)
	bell(m)

	-- Upstairs lounge (a mezzanine at y 12.4) with columns and a railing.
	local up = Kit.model(m, "Lounge")
	B(up, "LoungeFloor", 292, 311, 12, 12.4, 199, 247, K.Wood)
	for _, z in { 202, 220, 238 } do
		B(up, "Column", 292, 293, 0.4, 12, z, z + 1, K.White)
	end
	B(up, "Railing", 292, 292.4, 12.4, 15.9, 199, 229, K.White)
	B(up, "Railing", 292, 292.4, 12.4, 15.9, 235, 241.5, K.White)
	Kit.signBoard(
		up,
		"PoleSign",
		291.8,
		292,
		13.2,
		15.4,
		224.5,
		228.8,
		Enum.NormalId.Left,
		"Slide Pole!",
		K.Gold,
		K.Red
	)
	-- Couch, coffee table, TV, bean bags.
	CityParts.part(
		up,
		"Couch",
		Vector3.new(10, 1.6, 3),
		CFrame.new(302, 13.2, 201.5) * CFrame.Angles(0, math.pi, 0),
		K.Royal,
		{ className = "Seat" }
	)
	B(up, "CouchBack", 297, 307, 12.4, 16, 199, 200, K.Royal)
	B(up, "CouchArm", 296, 297, 12.4, 14.8, 199, 203, K.Royal)
	B(up, "CouchArm", 307, 308, 12.4, 14.8, 199, 203, K.Royal)
	B(up, "CoffeeTable", 300, 304, 12.4, 13.8, 206, 209, K.Wood)
	B(up, "TVStand", 299, 305, 12.4, 14.4, 214, 216, K.Dark)
	Kit.signBoard(up, "TV", 299, 305, 14.4, 18, 214.8, 215.2, Enum.NormalId.Front, "Hero News: Sunny!", K.Dark, K.Sky)
	for i, x in { 298, 302 } do
		CityParts.part(
			up,
			"BeanBag",
			Vector3.one * 2.4,
			CFrame.new(x, 13.6, 226),
			if i == 1 then K.Orange else K.Sky,
			{ className = "Seat", shape = Enum.PartType.Ball }
		)
	end

	-- Stairs up to the lounge (12 steps, each 1 stud up and 2 deep).
	local st = Kit.model(m, "Stairs")
	for i = 1, 12 do
		B(st, "Step", 268 + 2 * (i - 1), 268 + 2 * i, 0.4, 0.4 + i, 242, 247, if i % 2 == 0 then K.Wood else K.Butter)
	end

	-- Slide pole: step off the lounge beside it and land on the soft mat.
	local pole = Kit.model(m, "SlidePole")
	Kit.disc(pole, "SoftMat", 6, 0.5, 290, 0.9, 232, K.Sky)
	Kit.pillar(pole, "Pole", 0.7, 23.1, 290, 0.9, 232, K.Silver, NONE)

	-- Lockers under the lounge, and a bench.
	local lk = Kit.model(m, "Lockers")
	for i = 0, 4 do
		local z0 = 222 + 3 * i
		B(lk, "Locker", 309, 311, 0.4, 8.4, z0, z0 + 2.9, if i % 2 == 0 then K.Red else K.Sky)
		B(lk, "LockerVent", 308.9, 309, 6.5, 7.5, z0 + 0.6, z0 + 2.3, K.Silver, TRIM)
	end
	Kit.bench(lk, 304, 0.4, 229.5, math.rad(90), K.Wood)
end

---------------------------------------------------------------------------
-- Job Center kiosk (free job hats)
---------------------------------------------------------------------------

local HAT_COLORS = { fire = K.Red, chef = K.White, doctor = K.Mint, mail = K.Navy, builder = K.Butter }
local HAT_SHORT = { fire = "Fire", chef = "Chef", doctor = "Doctor", mail = "Mail", builder = "Builder" }

function Buildings.jobCenter(root: Instance)
	local m = Kit.model(root, "JobCenter")
	B(m, "KioskFloor", 223, 234, 0, 0.4, 114, 126, K.Wood)
	for _, x in { 223, 233.2 } do
		for _, z in { 114, 125.2 } do
			B(m, "Post", x, x + 0.8, 0.4, 10, z, z + 0.8, K.White)
		end
	end
	B(m, "KioskRoof", 222.5, 234.5, 10, 10.8, 113.5, 126.5, K.Royal)
	Kit.signBoard(
		m,
		"Sign",
		234.5,
		234.7,
		10,
		12.4,
		114.5,
		125.5,
		Enum.NormalId.Right,
		"Job Center: Free Hats!",
		K.Gold,
		K.Royal
	)
	Kit.ceilingLight(m, 228.5, 120, 10)
	local board = B(m, "Pegboard", 223.8, 224.4, 0.4, 8, 114.8, 125.2, K.Wood)
	action(board, "Take off hat", "Job Center", "hatoff", 10)
	Kit.signBoard(
		m,
		"HelpSign",
		224.4,
		224.6,
		6.9,
		7.8,
		116,
		124,
		Enum.NormalId.Right,
		"Pick a hat! Free to wear",
		K.White,
		K.Royal
	)
	for i, kind in JobHats.KINDS do
		local z = 113.2 + 2.4 * i
		local ped = B(m, "Pedestal", 224.4, 226.4, 0.4, 3.6, z - 0.8, z + 0.8, HAT_COLORS[kind.id] or K.White)
		action(ped, "Wear", kind.label, "hat:" .. kind.id, 8)
		local s = 1.25
		local origin = CFrame.new(225.4, 3.6 + 0.06 * s, z) * CFrame.Angles(0, math.rad(-90), 0)
		local hat = Kit.model(m, "HatDisplay")
		JobHats.buildParts(kind, hat, origin, s, true)
		Kit.signBoard(
			m,
			"HatLabel",
			224.4,
			224.6,
			5.2,
			6.3,
			z - 1.1,
			z + 1.1,
			Enum.NormalId.Right,
			HAT_SHORT[kind.id] or kind.label,
			K.White,
			K.Dark
		)
	end
end

return Buildings
