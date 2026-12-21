--[[
	CarDesigns
	----------
	Four original little cars, built from plain Parts (no meshes, no asset
	ids, no brands):

	  Mini         "Bubble Mini"   round pink car with a glass bubble top
	  Pickup       "Little Pickup" blue pickup with a cab and an open bed
	  Jeep         "Trail Jeep"    green open-top jeep with a roll bar
	  IceCreamVan  "Ice-Cream Van" cream van with a giant cone on the roof

	Car frame: the root part "Body" is the only solid part (a simple box).
	The car faces -Z (its LookVector). Its bottom hovers CarDrive.HOVER studs
	above the ground, so the root's centre is `rideHeight` above the ground;
	the wheels are decoration that just reach the ground.

	Every other part is welded to the root, Massless, CanCollide/CanTouch/
	CanQuery off. Seats stay in the Default collision group (touch is off on
	them; players get in with the car's prompt).

	CarDesigns.build(id, rootCFrame, static) -> Built
	  static = true builds an anchored showroom copy with no seats.
]]

local CarDrive = require(script.Parent.CarDrive)

local CarDesigns = {}

CarDesigns.CAR_GROUP = "Cars"

export type Built = {
	model: Model,
	root: BasePart,
	seat: VehicleSeat?,
	passengers: { Seat },
	rideHeight: number,
	halfLength: number,
	halfWidth: number,
	partCount: number,
}

type Ctx = {
	model: Model,
	root: BasePart,
	cf: CFrame,
	static: boolean,
	ride: number,
	count: number,
}

type Opts = {
	shape: Enum.PartType?,
	material: Enum.Material?,
	transparency: number?,
	shadow: boolean?,
	className: string?,
}

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local K = {
	Tire = rgb(46, 46, 54),
	Hub = rgb(236, 236, 240),
	Glass = rgb(176, 222, 255),
	Head = rgb(255, 246, 200),
	Tail = rgb(235, 60, 60),
	Trim = rgb(60, 62, 74),
	White = rgb(250, 250, 250),
}

local Y90 = CFrame.Angles(0, math.rad(90), 0) -- cylinder axis along Z
local Z90 = CFrame.Angles(0, 0, math.rad(90)) -- cylinder axis vertical

local function add(ctx: Ctx, name: string, size: Vector3, at: CFrame, color: Color3, opts: Opts?): BasePart
	local o: Opts = opts or {}
	local p = Instance.new(o.className or "Part") :: BasePart
	p.Name = name
	p.Size = size
	p.CFrame = ctx.cf * at
	p.Color = color
	p.Material = o.material or Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if o.shape and p:IsA("Part") then
		(p :: Part).Shape = o.shape
	end
	if o.transparency then
		p.Transparency = o.transparency
	end
	p.CastShadow = o.shadow ~= false
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.Anchored = ctx.static
	if not ctx.static then
		p.Massless = true
		p.CollisionGroup = CarDesigns.CAR_GROUP
		local w = Instance.new("WeldConstraint")
		w.Part0 = ctx.root
		w.Part1 = p
		w.Parent = p
	end
	p.Parent = ctx.model
	ctx.count += 1
	return p
end

-- Local y of something `h` studs above the ground.
local function above(ctx: Ctx, h: number): number
	return h - ctx.ride
end

local function wheels(ctx: Ctx, radius: number, x: number, zs: { number }, width: number?)
	local w = width or 0.9
	for _, z in zs do
		for _, side in { -1, 1 } do
			local at = CFrame.new(side * x, above(ctx, radius), z)
			add(ctx, "Wheel", Vector3.new(w, radius * 2, radius * 2), at, K.Tire, { shape = Enum.PartType.Cylinder })
			add(
				ctx,
				"Hub",
				Vector3.new(w + 0.08, radius * 1.1, radius * 1.1),
				at,
				K.Hub,
				{ shape = Enum.PartType.Cylinder, shadow = false }
			)
		end
	end
end

local function lamps(ctx: Ctx, x: number, y: number, frontZ: number, backZ: number, round: boolean)
	for _, side in { -1, 1 } do
		if round then
			add(ctx, "Headlight", Vector3.new(0.3, 0.9, 0.9), CFrame.new(side * x, y, frontZ) * Y90, K.Head, {
				shape = Enum.PartType.Cylinder,
				material = Enum.Material.Neon,
				shadow = false,
			})
		else
			add(ctx, "Headlight", Vector3.new(1.0, 0.55, 0.2), CFrame.new(side * x, y, frontZ), K.Head, {
				material = Enum.Material.Neon,
				shadow = false,
			})
		end
		add(ctx, "Taillight", Vector3.new(0.8, 0.5, 0.2), CFrame.new(side * x, y, backZ), K.Tail, {
			material = Enum.Material.Neon,
			shadow = false,
		})
	end
end

-- The driver's VehicleSeat (or, for a static copy, a plain cushion).
local function driverSeat(ctx: Ctx, built: Built, at: CFrame, color: Color3)
	if ctx.static then
		add(ctx, "SeatCushion", Vector3.new(2, 0.4, 2), at, color)
		return
	end
	local seat = add(ctx, "DriverSeat", Vector3.new(2, 0.4, 2), at, color, { className = "VehicleSeat" }) :: VehicleSeat
	seat.CollisionGroup = "Default"
	seat.HeadsUpDisplay = false
	seat.MaxSpeed = CarDrive.MAX_FORWARD
	seat.Disabled = false
	built.seat = seat
end

local function passengerSeat(ctx: Ctx, built: Built, at: CFrame, color: Color3)
	if ctx.static then
		add(ctx, "SeatCushion", Vector3.new(2, 0.4, 2), at, color)
		return
	end
	local seat = add(ctx, "PassengerSeat", Vector3.new(2, 0.4, 2), at, color, { className = "Seat" }) :: Seat
	seat.CollisionGroup = "Default"
	table.insert(built.passengers, seat)
end

---------------------------------------------------------------------------
-- Designs
---------------------------------------------------------------------------

export type Design = {
	id: string,
	label: string,
	color: Color3, -- main colour (also the pad colour)
	body: Vector3, -- the root box
	decorate: (ctx: Ctx, built: Built) -> (),
}

local designs: { [string]: Design } = {}
CarDesigns.ORDER = { "Mini", "Pickup", "Jeep", "IceCreamVan" }

designs.Mini = {
	id = "Mini",
	label = "Bubble Mini",
	color = rgb(255, 120, 160),
	body = Vector3.new(5.6, 2, 8.4),
	decorate = function(ctx, built)
		local c = designs.Mini.color
		-- Round nose and tail.
		for _, z in { -4.2, 4.2 } do
			add(ctx, "Bumper", Vector3.new(5.6, 2, 2), CFrame.new(0, 0, z), c, { shape = Enum.PartType.Cylinder })
		end
		add(ctx, "Stripe", Vector3.new(1.2, 0.06, 10.2), CFrame.new(0, 1.03, 0), K.White, { shadow = false })
		-- A glass bubble over the driver.
		add(ctx, "BubbleTop", Vector3.new(6, 6, 6), CFrame.new(0, 0.7, -0.4), K.Glass, {
			shape = Enum.PartType.Ball,
			transparency = 0.6,
			material = Enum.Material.Glass,
			shadow = false,
		})
		wheels(ctx, 1.1, 2.55, { -2.9, 2.9 })
		lamps(ctx, 1.7, 0.3, -5.15, 5.15, true)
		-- A little antenna with a ball on top.
		add(ctx, "Antenna", Vector3.new(0.15, 2.2, 0.15), CFrame.new(2.2, 2.1, 3.2), K.Trim, { shadow = false })
		add(
			ctx,
			"AntennaBall",
			Vector3.new(0.6, 0.6, 0.6),
			CFrame.new(2.2, 3.3, 3.2),
			rgb(255, 214, 60),
			{ shape = Enum.PartType.Ball }
		)
		driverSeat(ctx, built, CFrame.new(0, -0.1, -0.4), K.Trim)
		-- A rumble seat at the back for a friend.
		passengerSeat(ctx, built, CFrame.new(0, 0.9, 3.1), K.White)
	end,
}

designs.Pickup = {
	id = "Pickup",
	label = "Little Pickup",
	color = rgb(70, 140, 240),
	body = Vector3.new(6, 2, 11),
	decorate = function(ctx, built)
		local c = designs.Pickup.color
		-- Cab: four pillars, a roof and glass front and back.
		for _, x in { -2.8, 2.8 } do
			for _, z in { -3.1, 0.7 } do
				add(ctx, "Pillar", Vector3.new(0.35, 4, 0.35), CFrame.new(x, 3, z), c)
			end
			add(ctx, "Door", Vector3.new(0.3, 1.4, 3.5), CFrame.new(x * 1.02, 1.7, -1.2), c)
		end
		add(ctx, "CabRoof", Vector3.new(6, 0.35, 4.2), CFrame.new(0, 5.15, -1.2), c)
		add(ctx, "Windscreen", Vector3.new(5.25, 3.6, 0.15), CFrame.new(0, 3.1, -3.1), K.Glass, {
			transparency = 0.6,
			material = Enum.Material.Glass,
			shadow = false,
		})
		add(ctx, "BackWindow", Vector3.new(5.25, 2.2, 0.15), CFrame.new(0, 3.8, 0.7), K.Glass, {
			transparency = 0.6,
			material = Enum.Material.Glass,
			shadow = false,
		})
		-- Open bed.
		for _, x in { -2.85, 2.85 } do
			add(ctx, "BedRail", Vector3.new(0.3, 1.2, 4.7), CFrame.new(x, 1.6, 3.15), c)
		end
		add(ctx, "Tailgate", Vector3.new(6, 1.2, 0.3), CFrame.new(0, 1.6, 5.35), c)
		add(ctx, "Grille", Vector3.new(3.6, 1, 0.15), CFrame.new(0, 0, -5.55), K.Trim)
		add(ctx, "Bumper", Vector3.new(6.2, 0.6, 0.5), CFrame.new(0, -0.8, -5.6), K.Hub)
		wheels(ctx, 1.2, 2.6, { -3.4, 3.4 })
		lamps(ctx, 2.3, 0.3, -5.55, 5.55, false)
		driverSeat(ctx, built, CFrame.new(-1.3, 1.2, -1.2), K.Trim)
		passengerSeat(ctx, built, CFrame.new(1.3, 1.2, -1.2), K.Trim)
	end,
}

designs.Jeep = {
	id = "Jeep",
	label = "Trail Jeep",
	color = rgb(90, 190, 100),
	body = Vector3.new(6.2, 2.2, 10),
	decorate = function(ctx, built)
		-- Roll bar behind the front seats.
		for _, x in { -2.75, 2.75 } do
			add(ctx, "RollBarPost", Vector3.new(0.4, 3.4, 0.4), CFrame.new(x, 2.8, 1.5), K.Trim)
		end
		add(ctx, "RollBar", Vector3.new(5.9, 0.4, 0.4), CFrame.new(0, 4.5, 1.5), K.Trim)
		add(ctx, "Windscreen", Vector3.new(5.6, 1.8, 0.15), CFrame.new(0, 2.0, -2.3), K.Glass, {
			transparency = 0.55,
			material = Enum.Material.Glass,
			shadow = false,
		})
		add(ctx, "WindscreenFrame", Vector3.new(5.9, 0.25, 0.3), CFrame.new(0, 3.0, -2.3), K.Trim)
		add(ctx, "HoodStripe", Vector3.new(1.4, 0.06, 2.8), CFrame.new(0, 1.13, -3.5), K.White, { shadow = false })
		for _, z in { -5.2, 5.2 } do
			add(ctx, "Bumper", Vector3.new(6.5, 0.7, 0.6), CFrame.new(0, -0.6, z), K.Trim)
		end
		-- Spare wheel on the back.
		add(ctx, "SpareWheel", Vector3.new(0.8, 2.4, 2.4), CFrame.new(0, 0.7, 5.45) * Y90, K.Tire, {
			shape = Enum.PartType.Cylinder,
		})
		add(ctx, "SpareHub", Vector3.new(0.9, 1.2, 1.2), CFrame.new(0, 0.7, 5.45) * Y90, K.Hub, {
			shape = Enum.PartType.Cylinder,
			shadow = false,
		})
		wheels(ctx, 1.4, 2.8, { -3.2, 3.2 }, 1.1)
		lamps(ctx, 2.1, 0.4, -5.05, 5.05, true)
		driverSeat(ctx, built, CFrame.new(-1.3, 0.9, 0), K.Trim)
		passengerSeat(ctx, built, CFrame.new(1.3, 0.9, 0), K.Trim)
		passengerSeat(ctx, built, CFrame.new(0, 0.9, 3.2), K.Trim)
	end,
}

designs.IceCreamVan = {
	id = "IceCreamVan",
	label = "Ice-Cream Van",
	color = rgb(255, 236, 200),
	body = Vector3.new(6, 2, 11),
	decorate = function(ctx, built)
		local cream = designs.IceCreamVan.color
		local pink = rgb(255, 150, 196)
		ctx.root.Color = pink
		-- Box at the back, cab at the front.
		add(ctx, "Box", Vector3.new(6, 4.2, 6.6), CFrame.new(0, 3.1, 2.2), cream)
		add(ctx, "Band", Vector3.new(6.1, 0.6, 6.7), CFrame.new(0, 1.6, 2.2), pink)
		for _, x in { -2.8, 2.8 } do
			add(ctx, "Pillar", Vector3.new(0.35, 4, 0.35), CFrame.new(x, 3, -4.2), cream)
			add(ctx, "Door", Vector3.new(0.3, 1.2, 3), CFrame.new(x * 1.02, 1.6, -2.6), cream)
		end
		add(ctx, "CabRoof", Vector3.new(6, 0.35, 3.4), CFrame.new(0, 5.0, -2.6), cream)
		add(ctx, "Windscreen", Vector3.new(5.25, 3.6, 0.15), CFrame.new(0, 3.1, -4.2), K.Glass, {
			transparency = 0.6,
			material = Enum.Material.Glass,
			shadow = false,
		})
		-- Serving window with a striped awning on the right side.
		add(ctx, "ServingWindow", Vector3.new(0.12, 1.7, 3.2), CFrame.new(3.02, 3.5, 2.2), rgb(90, 70, 80))
		add(ctx, "Counter", Vector3.new(0.8, 0.2, 3.2), CFrame.new(3.35, 2.6, 2.2), cream)
		for i, z in { 1.2, 2.2, 3.2 } do
			add(
				ctx,
				"Awning",
				Vector3.new(1.3, 0.15, 1.0),
				CFrame.new(3.55, 4.75, z) * CFrame.Angles(0, 0, math.rad(-20)),
				if i % 2 == 1 then pink else K.White,
				{ shadow = false }
			)
		end
		-- The giant cone on the roof.
		add(ctx, "Cone", Vector3.new(2.2, 1.3, 1.3), CFrame.new(0, 6.3, 2.6) * Z90, rgb(222, 170, 100), {
			shape = Enum.PartType.Cylinder,
		})
		add(ctx, "Scoop", Vector3.new(2.3, 2.3, 2.3), CFrame.new(0, 7.8, 2.6), pink, { shape = Enum.PartType.Ball })
		add(ctx, "Cherry", Vector3.new(0.7, 0.7, 0.7), CFrame.new(0, 9.1, 2.6), K.Tail, { shape = Enum.PartType.Ball })
		wheels(ctx, 1.1, 2.55, { -3.6, 3.6 })
		lamps(ctx, 2.2, 0.3, -5.55, 5.55, true)
		driverSeat(ctx, built, CFrame.new(-1.3, 1.2, -2.6), K.Trim)
		passengerSeat(ctx, built, CFrame.new(1.3, 1.2, -2.6), K.Trim)
	end,
}

CarDesigns.designs = designs

function CarDesigns.get(id: string): Design?
	return designs[id]
end

-- Distance from the ground to the root's centre.
function CarDesigns.rideHeight(id: string): number
	local d = designs[id]
	return CarDrive.HOVER + (if d then d.body.Y else 2) / 2
end

function CarDesigns.build(id: string, rootCFrame: CFrame, static: boolean): Built
	local d = designs[id] or designs.Mini
	local model = Instance.new("Model")
	model.Name = d.id

	local root = Instance.new("Part")
	root.Name = "Body"
	root.Size = d.body
	root.CFrame = rootCFrame
	root.Color = d.color
	root.Material = Enum.Material.SmoothPlastic
	root.TopSurface = Enum.SurfaceType.Smooth
	root.BottomSurface = Enum.SurfaceType.Smooth
	root.Anchored = static
	root.CanCollide = true
	root.CanTouch = false
	if not static then
		root.CollisionGroup = CarDesigns.CAR_GROUP
		root.RootPriority = 100
		-- Slippery: walls stop the car instead of grabbing it.
		root.CustomPhysicalProperties = PhysicalProperties.new(1, 0, 0, 100, 100)
	end
	root.Parent = model
	model.PrimaryPart = root

	local ctx: Ctx = {
		model = model,
		root = root,
		cf = rootCFrame,
		static = static,
		ride = CarDesigns.rideHeight(d.id),
		count = 1,
	}
	local built: Built = {
		model = model,
		root = root,
		seat = nil,
		passengers = {},
		rideHeight = ctx.ride,
		halfLength = d.body.Z / 2,
		halfWidth = d.body.X / 2,
		partCount = 0,
	}
	d.decorate(ctx, built)
	built.partCount = ctx.count
	model:SetAttribute("CarDesign", d.id)
	return built
end

return CarDesigns
