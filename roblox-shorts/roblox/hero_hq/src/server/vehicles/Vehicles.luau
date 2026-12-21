--[[
	Vehicles
	--------
	The Brightville Car Lot (Zones id "CarLot", rect X 162..215, Z 95..150)
	and the free cars you can drive around town.

	  * The lot      paved lot with parking bays, a little glass showroom
	                 with a display car, a "Brightville Car Lot" sign by the
	                 street, four coloured car pads, lamps that glow at night
	                 and a driveway onto Main Street. Static parts go under
	                 workspace.BrightvilleCarLot.
	  * The cars     each pad has a "Get a car" prompt and its own design
	                 (CarDesigns.luau). You get one car at a time (a new one
	                 replaces your old one), it appears in the bay in front
	                 of the pad and you are sat in it. Friends can hop in with
	                 the car's "Get in" prompt; only the owner can drive.
	                 Cars go away when the owner leaves, or after 3 minutes
	                 with nobody in them. At most 20 cars in a server.
	  * Driving      no wheel physics (CarDrive.luau): the server reads the
	                 VehicleSeat's ThrottleFloat / SteerFloat every Heartbeat
	                 and sets a LinearVelocity (speed + hover) and an
	                 AlignOrientation (upright, heading). The driver is the
	                 network owner while seated (smooth on their screen);
	                 the server owns empty cars.
	  * Safety       cars are in collision group "Cars", which does not
	                 collide with players ("LifePlayer", the group Life puts
	                 characters in), NPCs ("LifeNPC"), "Characters" or other
	                 cars. So cars pass through people and never fling or
	                 push anyone; they still bump into the world.

	Two calls from Main.server.luau:
	    Vehicles.build()  -- static lot; skips if the model already exists
	    Vehicles.init()   -- prompts, cars, lamps (safe with no players)
	Nothing here uses asset ids, images, sounds or DataStores.
]]

local Lighting = game:GetService("Lighting")
local PhysicsService = game:GetService("PhysicsService")
local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.Parent.city.CityParts)
local DayNight = require(script.Parent.Parent.city.DayNight)
local RateLimiter = require(script.Parent.Parent.RateLimiter)
local CarDesigns = require(script.Parent.CarDesigns)
local CarDrive = require(script.Parent.CarDrive)

local C = Layout.Colors
local Vehicles = {}

local ROOT_NAME = "BrightvilleCarLot"
local CARS_NAME = "PlayerCars"
local CAR_GROUP = CarDesigns.CAR_GROUP
local PLAYER_GROUP = "LifePlayer" -- characters (registered by world/Life.luau too)
local NPC_GROUP = "LifeNPC"
local CHARACTER_GROUP = "Characters"

Vehicles.MAX_CARS = 20
Vehicles.IDLE_SECONDS = 180
Vehicles.RIDER_MASS = 25 -- mass budget per seat when sizing the drive force

local PAVE_TOP = 0.3
-- Bays (car spawn spots) and pads: one per design, west to east.
local BAY_XS = { 170, 182, 194, 206 }
local BAY_Z = 117
local PAD_Z = 130

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local P = {
	Asphalt = rgb(92, 98, 114),
	Line = rgb(250, 250, 250),
	Edge = rgb(255, 210, 70),
	Sky = rgb(120, 196, 255),
	Steel = rgb(70, 74, 90),
	Cream = rgb(255, 244, 214),
	WarmLight = rgb(255, 226, 170),
	Orange = rgb(255, 140, 50),
	Glass = rgb(190, 228, 255),
}

---------------------------------------------------------------------------
-- Build: the static lot
---------------------------------------------------------------------------

local function glowAtNight(p: BasePart)
	p:SetAttribute("NightGlow", true)
end

local function lamp(parent: Instance, x: number, z: number, dirX: number)
	local m = CityParts.model(parent, "LotLamp")
	CityParts.standing(m, "Base", Vector3.new(1.4, 0.8, 1.4), x, PAVE_TOP, z, P.Steel)
	CityParts.pillar(m, "Post", 0.5, 12, x, PAVE_TOP + 0.8, z, P.Steel)
	local topY = PAVE_TOP + 12.8
	CityParts.part(m, "Arm", Vector3.new(2.8, 0.3, 0.3), CFrame.new(x + dirX * 1.3, topY, z), P.Steel)
	CityParts.part(m, "Lantern", Vector3.new(1.3, 0.5, 1.3), CFrame.new(x + dirX * 2.5, topY - 0.2, z), P.Steel)
	local bulb = CityParts.part(
		m,
		"LampBulb",
		Vector3.new(1, 1, 1),
		CFrame.new(x + dirX * 2.5, topY - 0.85, z),
		P.Cream,
		{ shape = Enum.PartType.Ball, canCollide = false, castShadow = false }
	)
	glowAtNight(bulb)
	local light = Instance.new("PointLight")
	light.Name = "LotLight"
	light.Range = 30
	light.Brightness = 1.4
	light.Color = P.WarmLight
	light.Shadows = false
	light.Enabled = false
	light.Parent = bulb
end

local function buildShowroom(parent: Instance): number
	local m = CityParts.model(parent, "Showroom")
	local cx, cz = 188, 143.5
	local floorTop = PAVE_TOP + 0.3
	CityParts.standing(m, "ShowroomFloor", Vector3.new(28, 0.3, 11), cx, PAVE_TOP, cz, C.White)
	CityParts.standing(m, "BackWall", Vector3.new(28, 8, 0.6), cx, floorTop, 148.7, P.Sky)
	for _, x in { 174.3, 201.7 } do
		CityParts.standing(m, "SideWall", Vector3.new(0.6, 8, 10.4), x, floorTop, 143.2, P.Sky)
	end
	for _, x in { 179.3, 196.7 } do
		CityParts.standing(m, "Window", Vector3.new(9.4, 6, 0.2), x, floorTop, 138.3, P.Glass, {
			transparency = 0.6,
			material = Enum.Material.Glass,
			castShadow = false,
		})
	end
	CityParts.standing(m, "Header", Vector3.new(28, 2, 0.6), cx, floorTop + 6, 138.3, C.White)
	local roofY = floorTop + 8
	CityParts.standing(m, "Roof", Vector3.new(30, 0.6, 12.6), cx, roofY, 143.3, C.White)
	local sign = CityParts.standing(m, "LotSign", Vector3.new(20, 3, 0.5), cx, roofY + 0.6, 138.0, C.Gold)
	CityParts.sign(sign, Enum.NormalId.Front, "Brightville Car Lot", C.Royal)
	CityParts.standing(m, "SignTrim", Vector3.new(20.4, 0.4, 0.7), cx, roofY + 3.6, 138.0, C.Royal)

	-- Inside: a counter, a board and a display car on a disc.
	CityParts.standing(m, "Counter", Vector3.new(6, 3, 2), 196, floorTop, 145.5, C.Wood)
	local board = CityParts.part(
		m,
		"LotStatus",
		Vector3.new(12, 2.4, 0.2),
		CFrame.new(191, floorTop + 4.5, 148.3),
		C.White,
		CityParts.trim()
	)
	CityParts.sign(board, Enum.NormalId.Front, "Free cars! Pick a pad outside.", C.Royal)
	local lightPart = CityParts.part(
		m,
		"CeilingLight",
		Vector3.new(6, 0.2, 2),
		CFrame.new(cx, roofY - 0.1, 143.5),
		P.Cream,
		CityParts.trim(Enum.Material.Neon)
	)
	local light = Instance.new("PointLight")
	light.Name = "LotLight"
	light.Range = 18
	light.Brightness = 1.2
	light.Color = P.WarmLight
	light.Shadows = false
	light.Enabled = false
	light.Parent = lightPart

	CityParts.disc(m, "DisplayDisc", 10, 0.2, 182, floorTop + 0.2, cz, rgb(220, 224, 232))
	local ride = CarDesigns.rideHeight("Mini")
	local display =
		CarDesigns.build("Mini", CFrame.new(182, floorTop + 0.2 + ride, cz) * CFrame.Angles(0, math.rad(90), 0), true)
	display.model.Name = "DisplayCar"
	display.model.Parent = m
	return display.partCount
end

local function buildPad(parent: Instance, design: CarDesigns.Design, x: number)
	local m = CityParts.model(parent, "CarPad_" .. design.id)
	local rim = CityParts.disc(m, "PadRim", 8, 0.06, x, PAVE_TOP + 0.06, PAD_Z, C.White)
	glowAtNight(rim)
	local pad = CityParts.disc(m, "CarPad", 7, 0.06, x, PAVE_TOP + 0.12, PAD_Z, design.color)
	pad:SetAttribute("CarDesign", design.id)
	pad:SetAttribute("BayX", x)
	pad:SetAttribute("BayZ", BAY_Z)
	-- Name sign behind the pad, facing the bays.
	local postZ = PAD_Z + 4.6
	CityParts.standing(m, "SignPost", Vector3.new(0.4, 3.6, 0.4), x, PAVE_TOP, postZ, P.Steel)
	local board = CityParts.standing(m, "PadSign", Vector3.new(5, 1.4, 0.3), x, PAVE_TOP + 3.6, postZ, design.color)
	CityParts.sign(board, Enum.NormalId.Front, design.label, C.Dark)
end

function Vehicles.build()
	if workspace:FindFirstChild(ROOT_NAME) then
		return
	end
	local before = CityParts.count
	local root = Instance.new("Model")
	root.Name = ROOT_NAME

	-- Paving, driveway and painted lines.
	CityParts.part(root, "LotPaving", Vector3.new(53, 0.2, 55), CFrame.new(188.5, PAVE_TOP - 0.1, 122.5), P.Asphalt)
	CityParts.part(root, "Driveway", Vector3.new(14, 0.2, 5), CFrame.new(205, PAVE_TOP - 0.1, 92.5), P.Asphalt)
	local lineY = PAVE_TOP + 0.02
	for i = 0, #BAY_XS do
		local x = BAY_XS[1] - 6 + i * 12
		CityParts.part(
			root,
			"ParkingLine",
			Vector3.new(0.4, 0.04, 14),
			CFrame.new(x, lineY, BAY_Z),
			P.Line,
			CityParts.trim()
		)
	end
	CityParts.part(
		root,
		"BayEndLine",
		Vector3.new(48.4, 0.04, 0.4),
		CFrame.new(188, lineY, BAY_Z + 7),
		P.Line,
		CityParts.trim()
	)
	for _, e in { { 188.5, 149.7, 53, 0.6 }, { 162.3, 122.5, 0.6, 55 }, { 214.7, 122.5, 0.6, 55 } } do
		CityParts.part(
			root,
			"EdgeLine",
			Vector3.new(e[3], 0.04, e[4]),
			CFrame.new(e[1], lineY, e[2]),
			P.Edge,
			CityParts.trim()
		)
	end

	-- Big sign by the street.
	local pylon = CityParts.model(root, "StreetSign")
	for _, x in { 165, 175 } do
		CityParts.pillar(pylon, "SignPost", 0.6, 10, x, PAVE_TOP, 98, P.Steel)
	end
	local board = CityParts.standing(pylon, "SignBoard", Vector3.new(12, 3.2, 0.5), 170, PAVE_TOP + 7, 98, C.Royal)
	CityParts.sign(board, Enum.NormalId.Front, "Brightville Car Lot", C.White)
	CityParts.sign(board, Enum.NormalId.Back, "Brightville Car Lot", C.White)
	CityParts.standing(pylon, "SignTrim", Vector3.new(12.4, 0.4, 0.7), 170, PAVE_TOP + 10.2, 98, C.Gold)

	-- Pads.
	for i, id in CarDesigns.ORDER do
		local design = CarDesigns.get(id)
		if design then
			buildPad(root, design, BAY_XS[i])
		end
	end

	local displayParts = buildShowroom(root)

	-- Lamps on the four corners.
	lamp(root, 164.5, 106, 1)
	lamp(root, 213.5, 106, -1)
	lamp(root, 164.5, 147, 1)
	lamp(root, 213.5, 147, -1)

	-- Cones by the driveway and planters by the showroom.
	for _, x in { 197, 213 } do
		CityParts.pillar(root, "TrafficCone", 0.9, 1.6, x, PAVE_TOP, 97, P.Orange)
		CityParts.disc(root, "ConeBand", 1.0, 0.25, x, PAVE_TOP + 1.1, 97, C.White, CityParts.trim())
	end
	for _, x in { 170.5, 205.5 } do
		CityParts.standing(root, "Planter", Vector3.new(3, 1.2, 3), x, PAVE_TOP, 141, C.Wood)
		CityParts.part(
			root,
			"Bush",
			Vector3.new(3, 3, 3),
			CFrame.new(x, PAVE_TOP + 2.4, 141),
			C.Leaf,
			{ shape = Enum.PartType.Ball, material = Enum.Material.Grass }
		)
	end

	local count = CityParts.count - before + displayParts
	root:SetAttribute("PartCount", count)
	root.Parent = workspace
end

---------------------------------------------------------------------------
-- Init: cars
---------------------------------------------------------------------------

type Car = {
	owner: Player,
	design: string,
	built: CarDesigns.Built,
	rig: CarDrive.Rig,
	state: CarDrive.State,
	prompt: ProximityPrompt,
	lastUsed: number,
	conns: { RBXScriptConnection },
}

local cars: { [number]: Car } = {} -- by owner UserId
local carCount = 0
local carsFolder: Folder? = nil
local rayParams: RaycastParams? = nil
local statusLabel: TextLabel? = nil
local statusToken = 0
local padLimiter = RateLimiter.new(3, 20, 2.5)
local enterLimiter = RateLimiter.new(8, 10, 0.5)
local initialized = false

local function ensureGroup(name: string)
	if not PhysicsService:IsCollisionGroupRegistered(name) then
		PhysicsService:RegisterCollisionGroup(name)
	end
end

local function setupGroups()
	for _, g in { CAR_GROUP, CHARACTER_GROUP, PLAYER_GROUP, NPC_GROUP } do
		ensureGroup(g)
	end
	for _, g in { CAR_GROUP, CHARACTER_GROUP, PLAYER_GROUP, NPC_GROUP } do
		PhysicsService:CollisionGroupSetCollidable(CAR_GROUP, g, false)
	end
end

local function tagCharacterPart(inst: Instance)
	if inst:IsA("BasePart") and inst.CollisionGroup == "Default" then
		inst.CollisionGroup = PLAYER_GROUP
	end
end

local function onCharacter(character: Model)
	for _, d in character:GetDescendants() do
		tagCharacterPart(d)
	end
	character.DescendantAdded:Connect(tagCharacterPart)
end

local function flashStatus(text: string)
	local label = statusLabel
	if not label then
		return
	end
	statusToken += 1
	local token = statusToken
	local old = "Free cars! Pick a pad outside."
	label.Text = text
	task.delay(4, function()
		if statusToken == token then
			label.Text = old
		end
	end)
end

local function groundBelow(origin: Vector3): number?
	if not rayParams then
		return nil
	end
	local hit = workspace:Raycast(origin, Vector3.new(0, -60, 0), rayParams)
	return if hit then hit.Position.Y else nil
end

local function humanoidOf(player: Player): (Humanoid?, BasePart?)
	local character = player.Character
	if not character then
		return nil, nil
	end
	local h = character:FindFirstChildOfClass("Humanoid")
	local hrp = character:FindFirstChild("HumanoidRootPart")
	if not h or h.Health <= 0 or not hrp or not hrp:IsA("BasePart") then
		return nil, nil
	end
	return h, hrp
end

local function despawn(userId: number)
	local car = cars[userId]
	if not car then
		return
	end
	cars[userId] = nil
	carCount -= 1
	for _, c in car.conns do
		c:Disconnect()
	end
	car.built.model:Destroy()
end

local function seatsOf(car: Car): { Seat | VehicleSeat }
	local list: { Seat | VehicleSeat } = {}
	if car.built.seat then
		table.insert(list, car.built.seat)
	end
	for _, s in car.built.passengers do
		table.insert(list, s)
	end
	return list
end

local function anyoneIn(car: Car): boolean
	for _, s in seatsOf(car) do
		if s.Occupant then
			return true
		end
	end
	return false
end

local function updatePrompt(car: Car)
	local free = false
	for _, s in seatsOf(car) do
		if not s.Occupant then
			free = true
		end
	end
	car.prompt.Enabled = free
end

-- Puts someone who just got out next to the car (on the ground, not inside it).
local function placeBeside(car: Car, humanoid: Humanoid, side: number)
	local root = car.built.root
	local character = humanoid.Parent
	if not root.Parent or not character or not character:IsA("Model") then
		return
	end
	if humanoid.Health <= 0 or humanoid.SeatPart ~= nil then
		return
	end
	local at = (root.CFrame * CFrame.new(side * (car.built.halfWidth + 2.5), 0, 0)).Position
	local ground = groundBelow(Vector3.new(at.X, root.Position.Y + 2, at.Z)) or (root.Position.Y - car.built.rideHeight)
	local yaw = CFrame.Angles(0, car.state.yaw, 0)
	character:PivotTo(CFrame.new(at.X, ground + 3.2, at.Z) * yaw)
end

local function sitIn(seat: Seat | VehicleSeat, humanoid: Humanoid)
	if humanoid.SeatPart then
		humanoid.Sit = false
	end
	seat:Sit(humanoid)
end

local function watchSeat(car: Car, seat: Seat | VehicleSeat, isDriver: boolean)
	local current: Humanoid? = nil
	local side = if isDriver then -1 else 1
	local conn = seat:GetPropertyChangedSignal("Occupant"):Connect(function()
		local occ = seat.Occupant
		car.lastUsed = os.clock()
		if occ then
			local player = Players:GetPlayerFromCharacter(occ.Parent)
			if isDriver and player ~= car.owner then
				-- Only the owner drives; anyone else is put back out.
				local weld = seat:FindFirstChild("SeatWeld")
				if weld then
					weld:Destroy()
				end
				occ.Sit = false
			elseif isDriver then
				pcall(function()
					car.built.root:SetNetworkOwner(car.owner)
				end)
			end
		else
			if isDriver then
				pcall(function()
					car.built.root:SetNetworkOwner(nil)
				end)
			end
			local left = current
			if left then
				task.delay(0.15, placeBeside, car, left, side)
			end
		end
		current = seat.Occupant
		updatePrompt(car)
	end)
	table.insert(car.conns, conn)
end

local function onEnterPrompt(car: Car, player: Player)
	if not enterLimiter:check(player.UserId) then
		return
	end
	local humanoid = humanoidOf(player)
	if not humanoid or humanoid.SeatPart then
		return
	end
	local seat = car.built.seat
	if player == car.owner and seat and not seat.Occupant then
		sitIn(seat, humanoid)
		return
	end
	for _, s in car.built.passengers do
		if not s.Occupant then
			sitIn(s, humanoid)
			return
		end
	end
end

-- The first bay with no car in it, starting with the pad's own bay.
local function pickSpot(preferredX: number): Vector3
	local order = { preferredX }
	for _, x in BAY_XS do
		if x ~= preferredX then
			table.insert(order, x)
		end
	end
	for _, x in order do
		local spot = Vector3.new(x, 0, BAY_Z)
		local busy = false
		for _, car in cars do
			local p = car.built.root.Position
			if (Vector3.new(p.X, 0, p.Z) - spot).Magnitude < 7 then
				busy = true
				break
			end
		end
		if not busy then
			return spot
		end
	end
	return Vector3.new(preferredX, 0, BAY_Z)
end

local function spawnCar(player: Player, pad: BasePart)
	local folder = carsFolder
	if not folder then
		return
	end
	local humanoid = humanoidOf(player)
	if not humanoid then
		return
	end
	local designId = pad:GetAttribute("CarDesign")
	local bayX = pad:GetAttribute("BayX")
	if type(designId) ~= "string" or type(bayX) ~= "number" then
		return
	end
	despawn(player.UserId)
	if carCount >= Vehicles.MAX_CARS then
		flashStatus("All cars are out! Try again soon.")
		return
	end

	local spot = pickSpot(bayX)
	local ride = CarDesigns.rideHeight(designId)
	local built = CarDesigns.build(designId, CFrame.new(spot.X, PAVE_TOP + ride, spot.Z), false)
	built.model.Name = "Car_" .. tostring(player.UserId)
	built.model:SetAttribute("OwnerUserId", player.UserId)
	local root = built.root
	local mass = root:GetMass() + Vehicles.RIDER_MASS * (1 + #built.passengers)
	local rig = CarDrive.attach(root, mass, 0)

	local design = CarDesigns.get(designId)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "CarGetIn"
	prompt.ActionText = "Get in"
	prompt.ObjectText = if design then design.label else "Car"
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = root

	local car: Car = {
		owner = player,
		design = designId,
		built = built,
		rig = rig,
		state = CarDrive.newState(0),
		prompt = prompt,
		lastUsed = os.clock(),
		conns = {},
	}
	cars[player.UserId] = car
	carCount += 1

	built.model.Parent = folder
	pcall(function()
		root:SetNetworkOwner(nil)
	end)
	if built.seat then
		watchSeat(car, built.seat, true)
	end
	for _, s in built.passengers do
		watchSeat(car, s, false)
	end
	table.insert(
		car.conns,
		prompt.Triggered:Connect(function(who: Player)
			onEnterPrompt(car, who)
		end)
	)
	if built.seat then
		sitIn(built.seat, humanoid)
	end
end

local function stepCar(userId: number, car: Car, dt: number)
	local root = car.built.root
	if not root.Parent then
		despawn(userId)
		return
	end
	local pos = root.Position
	if pos.Y < -40 then
		despawn(userId)
		return
	end
	local seat = car.built.seat
	local throttle, steer = 0, 0
	if seat and seat.Occupant then
		throttle = seat.ThrottleFloat
		steer = seat.SteerFloat
	end
	local state = car.state
	local heading = CFrame.Angles(0, state.yaw, 0)
	local actual = root.AssemblyLinearVelocity:Dot(heading.LookVector)
	CarDrive.step(state, throttle, steer, dt, actual)

	heading = CFrame.Angles(0, state.yaw, 0)
	local look = heading.LookVector
	local under = groundBelow(pos)
	local ahead: number? = nil
	if math.abs(state.speed) > 0.5 then
		local dir = if state.speed > 0 then look else -look
		ahead = groundBelow(pos + dir * (car.built.halfLength + 1.5) + Vector3.new(0, 1, 0))
	end
	local vy = CarDrive.hoverVelocity(pos.Y, CarDrive.chooseGround(under, ahead), car.built.rideHeight)
	local vel = CarDrive.edgeClamp(pos, Vector3.new(look.X * state.speed, vy, look.Z * state.speed))
	car.rig.linear.VectorVelocity = vel
	car.rig.align.CFrame = heading
end

local function onHeartbeat(dt: number)
	if carCount == 0 then
		return
	end
	for userId, car in cars do
		local ok, err = pcall(stepCar, userId, car, dt)
		if not ok then
			warn("[Vehicles] car step error: " .. tostring(err))
			despawn(userId)
		end
	end
end

-- Every few seconds: remove cars that sat empty too long or lost their owner.
local function sweep()
	while true do
		task.wait(5)
		local now = os.clock()
		for userId, car in cars do
			if car.owner.Parent == nil then
				despawn(userId)
			elseif anyoneIn(car) then
				car.lastUsed = now
			elseif now - car.lastUsed > Vehicles.IDLE_SECONDS then
				despawn(userId)
			end
		end
	end
end

local function wireNight(lot: Instance)
	local lights: { Light } = {}
	local glows: { BasePart } = {}
	for _, d in lot:GetDescendants() do
		if d:IsA("Light") and d.Name == "LotLight" then
			table.insert(lights, d)
		elseif d:IsA("BasePart") and d:GetAttribute("NightGlow") == true then
			table.insert(glows, d)
		end
	end
	local was: boolean? = nil
	local function apply()
		local night = DayNight.isNight(Lighting.ClockTime)
		if night == was then
			return
		end
		was = night
		for _, l in lights do
			l.Enabled = night
		end
		for _, p in glows do
			p.Material = if night then Enum.Material.Neon else Enum.Material.SmoothPlastic
		end
	end
	apply()
	Lighting:GetPropertyChangedSignal("ClockTime"):Connect(apply)
end

local function wirePads(lot: Instance)
	for _, d in lot:GetDescendants() do
		if d:IsA("BasePart") and d.Name == "CarPad" and type(d:GetAttribute("CarDesign")) == "string" then
			local design = CarDesigns.get(d:GetAttribute("CarDesign") :: string)
			local prompt = Instance.new("ProximityPrompt")
			prompt.Name = "GetACar"
			prompt.ActionText = "Get a car"
			prompt.ObjectText = if design then design.label else "Car"
			prompt.HoldDuration = 0.3
			prompt.MaxActivationDistance = 10
			prompt.RequiresLineOfSight = false
			prompt.Parent = d
			prompt.Triggered:Connect(function(player: Player)
				if not padLimiter:check(player.UserId) then
					return
				end
				spawnCar(player, d)
			end)
		end
	end
end

function Vehicles.init()
	if initialized then
		return
	end
	initialized = true

	local okGroups, groupErr = pcall(setupGroups)
	if not okGroups then
		warn("[Vehicles] collision groups not set: " .. tostring(groupErr))
	end

	local folder = workspace:FindFirstChild(CARS_NAME)
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = CARS_NAME
		folder.Parent = workspace
	end
	carsFolder = folder :: Folder

	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	params.FilterDescendantsInstances = { folder }
	params.RespectCanCollide = true
	params.CollisionGroup = CAR_GROUP
	rayParams = params

	local lot = workspace:FindFirstChild(ROOT_NAME)
	if lot then
		wirePads(lot)
		wireNight(lot)
		local board = lot:FindFirstChild("LotStatus", true)
		local gui = board and board:FindFirstChildOfClass("SurfaceGui")
		local label = gui and gui:FindFirstChild("Label")
		if label and label:IsA("TextLabel") then
			statusLabel = label
		end
	end

	local function onPlayer(player: Player)
		if player.Character then
			onCharacter(player.Character)
		end
		player.CharacterAdded:Connect(onCharacter)
	end
	for _, player in Players:GetPlayers() do
		onPlayer(player)
	end
	Players.PlayerAdded:Connect(onPlayer)
	Players.PlayerRemoving:Connect(function(player: Player)
		despawn(player.UserId)
		padLimiter:clear(player.UserId)
		enterLimiter:clear(player.UserId)
	end)

	RunService.Heartbeat:Connect(onHeartbeat)
	task.spawn(sweep)
end

-- For tests.
Vehicles._cars = cars
Vehicles._spawnCar = spawnCar
Vehicles._stepCar = stepCar

return Vehicles
