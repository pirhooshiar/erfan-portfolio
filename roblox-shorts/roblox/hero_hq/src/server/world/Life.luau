--[[
	Life
	----
	Makes Brightville feel lived-in: townspeople, traffic, ambient sound and
	small town events. Everything is built from parts in code. No brands, no
	real people, no prompts, nothing clickable, no text bubbles.

	Usage (from the server, AFTER WorldBuilder.build() and Decor.init()):

	    require(script.Parent.world.Life).init()

	What it adds (all under workspace.BrightvilleLife):

	  * People   - 28 R6 townspeople (RigBuilder). Walkers follow a small
	               waypoint graph with Humanoid:MoveTo (plaza ring, plaza
	               promenade, sidewalks + crosswalk, gym path). They sit on
	               Decor benches / bean bags (real Seats, found at runtime; the
	               sit is faked so the Seat stays free for players), queue at
	               the ice-cream cart, snack cart and stalls, chat in small
	               groups, cheer at the giant screen, pass a ball, swing, dance,
	               sell balloons, busk, deliver mail and walk a block dog.
	               All NPC parts sit in the "LifeNPC" collision group, which
	               never collides with players ("LifePlayer") or each other.
	  * Traffic  - 4 cars, a little bus and an ice-cream truck looping on
	               Layout.Road. The server owns the state (distance + speed at
	               10 Hz, published as an attribute); the client CFrames the
	               anchored parts every frame and spins the wheels. Vehicles
	               stop at the crosswalk when anyone is near it, and for
	               anyone standing in their lane.
	  * Audio    - fountain water and a light music loop near the plaza and
	               the dance-stage spot (3D, fading with distance). Bird chirps
	               are played by the client. Only Roblox-owned ids are used;
	               missing ones are TODOs and are skipped.
	  * Events   - every few minutes, one at a time: fireworks + confetti over
	               the giant screen, a mini flag parade round the fountain, or
	               a balloon release from the balloon seller. Townspeople cheer.

	Film-safe: while workspace:GetAttribute("FilmScene") == true the whole
	BrightvilleLife model is parked in ServerStorage (hidden for everyone,
	AI and traffic paused, events cancelled) and comes back after.

	Animations are played by src/client/Life.client.luau on each client's
	Animator. The server only sets attributes:
	  Pose     ""|"sit"|"swing"|"dance"|"play"|"ball"
	  Gesture  "wave"|"point"|"cheer"|"laugh"  (+ GestureN counter)
]]

local Players = game:GetService("Players")
local PhysicsService = game:GetService("PhysicsService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local ServerStorage = game:GetService("ServerStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local RigBuilder = require(script.Parent.Parent.RigBuilder)
local Decor = require(script.Parent.Decor)

local C = Layout.Colors
local V = Vector3.new

local Life = {}

local ROOT_NAME = "BrightvilleLife"
local NPC_GROUP = "LifeNPC"
local PLAYER_GROUP = "LifePlayer"
local TICK = 0.1 -- AI + traffic decisions at 10 Hz
local SEAT_RADIUS = 30 -- how far from a graph node a seat / queue may be
local rng = Random.new(2026)

---------------------------------------------------------------------------
-- Audio. Every id here is owned by the Roblox account (creator id 1) and is
-- free to use in any experience. Checked against the Creator Store toolbox
-- API (items/details -> creator.id == 1) on 2026-12-20.
-- A nil entry is a TODO: it is skipped safely (nothing is created).
---------------------------------------------------------------------------

Life.AUDIO = {
	music = 15930255433, -- "Roblox_RetroFluteMusic_01" (Music, 108 s, Roblox)
	fountain = 75232856473344, -- "WellWater_DrippyLoop_01" (SFX loop, Roblox)
	crowd = nil, -- TODO: no Roblox-owned soft crowd murmur found. Add a verified id to enable.
	cheer = nil, -- TODO: no Roblox-owned crowd cheer found. Add a verified id to enable.
	fanfare = 12222253, -- "victory.wav" (Roblox) - short event sting
	pop = 15675055424, -- "Roblox_UI_Cute_Pop" (Roblox) - firework / balloon pops
	whoosh = 12222200, -- "swoosh.wav" (Roblox) - firework launch
	birds = { 79205036324023, 99631809815420, 106557401612525 }, -- "BirdHello_01/02/03" (Roblox)
}

---------------------------------------------------------------------------
-- Palette (warm skin tones only, bright kid-friendly clothes)
---------------------------------------------------------------------------

local function rgb(r: number, g: number, b: number): Color3
	return Color3.fromRGB(r, g, b)
end

local P = {
	-- skin
	Peach = C.SkinPeach,
	Pale = C.SkinPale,
	Warm = C.SkinWarm,
	Tan = rgb(176, 122, 88),
	Brown = rgb(132, 90, 64),
	Deep = rgb(98, 66, 48),
	-- hair
	HBrown = rgb(96, 62, 40),
	HDark = rgb(44, 34, 30),
	HBlond = rgb(230, 196, 120),
	HRed = rgb(190, 92, 50),
	HGray = rgb(186, 186, 194),
	HWhite = rgb(238, 238, 242),
	-- clothes
	Coral = rgb(250, 128, 114),
	Teal = rgb(40, 170, 170),
	Mint = rgb(120, 220, 180),
	Lilac = rgb(190, 160, 230),
	Sky = rgb(110, 190, 255),
	Lime = rgb(150, 220, 80),
	Orange = rgb(255, 150, 60),
	Pink = rgb(255, 150, 196),
	Navy = rgb(40, 56, 110),
	Denim = rgb(70, 100, 160),
	Khaki = rgb(190, 170, 120),
	Cream = rgb(255, 244, 214),
	Plum = rgb(130, 70, 120),
	Mustard = rgb(220, 170, 50),
	Forest = rgb(46, 120, 80),
	Gray = rgb(130, 130, 140),
	Mail = rgb(60, 100, 170),
	Brownish = rgb(120, 82, 52),
	Shoe = rgb(60, 60, 70),
	Glass = rgb(170, 220, 255),
	Tire = rgb(40, 40, 46),
}

local BALLOON_COLORS = { C.Red, C.Gold, C.Royal, P.Pink, P.Lime, P.Lilac, P.Orange, P.Sky }

---------------------------------------------------------------------------
-- Small helpers
---------------------------------------------------------------------------

local function flat(v: Vector3): Vector3
	return V(v.X, 0, v.Z)
end

local function flatDist(a: Vector3, b: Vector3): number
	local dx, dz = a.X - b.X, a.Z - b.Z
	return math.sqrt(dx * dx + dz * dz)
end

local function newFolder(parent: Instance, name: string): Folder
	local f = Instance.new("Folder")
	f.Name = name
	f.Parent = parent
	return f
end

-- Distance from point p to the segment a-b on the ground (X/Z).
local function segDist(p: Vector3, a: Vector3, b: Vector3): number
	local ab = flat(b - a)
	local ap = flat(p - a)
	local len2 = ab:Dot(ab)
	local t = if len2 > 0 then math.clamp(ap:Dot(ab) / len2, 0, 1) else 0
	return (ap - ab * t).Magnitude
end

-- True if a ground point is inside one of Layout.ShotSightlines.
local function inSightline(p: Vector3, margin: number?): boolean
	for _, line in Layout.ShotSightlines do
		if segDist(p, line.from, line.to) < line.width / 2 + (margin or 1) then
			return true
		end
	end
	return false
end

local lifeRoot: Model? = nil

local function castParams(): RaycastParams
	local params = RaycastParams.new()
	params.FilterType = Enum.RaycastFilterType.Exclude
	local exclude: { Instance } = {}
	if lifeRoot then
		table.insert(exclude, lifeRoot)
	end
	for _, plr in Players:GetPlayers() do
		if plr.Character then
			table.insert(exclude, plr.Character)
		end
	end
	params.FilterDescendantsInstances = exclude
	params.RespectCanCollide = true
	return params
end

-- Floor height under a point (plaza paving, sidewalk, grass, a future stage...).
local function groundY(x: number, z: number): number
	local hit = workspace:Raycast(V(x, 8, z), V(0, -16, 0), castParams())
	if hit then
		return hit.Position.Y
	end
	return 0
end

-- True if a person-sized sphere can walk the straight line a -> b
-- (above the floor and curbs, so only real obstacles count).
local function clearLine(a: Vector3, b: Vector3): boolean
	local from = V(a.X, 2.7, a.Z)
	local dir = V(b.X, 2.7, b.Z) - from
	if dir.Magnitude < 0.2 then
		return true
	end
	local params = castParams()
	local ok, hit = pcall(function()
		return workspace:Spherecast(from, 0.9, dir, params)
	end)
	if not ok then
		hit = workspace:Raycast(from, dir, params)
	end
	return hit == nil
end

local function nearestPlayerDist(pos: Vector3, playerPos: { Vector3 }): number
	local best = math.huge
	for _, p in playerPos do
		local d = flatDist(p, pos)
		if d < best then
			best = d
		end
	end
	return best
end

---------------------------------------------------------------------------
-- Collision groups (NPCs never block or push players)
---------------------------------------------------------------------------

local function setupCollisionGroups()
	for _, name in { NPC_GROUP, PLAYER_GROUP } do
		if not PhysicsService:IsCollisionGroupRegistered(name) then
			PhysicsService:RegisterCollisionGroup(name)
		end
	end
	PhysicsService:CollisionGroupSetCollidable(NPC_GROUP, PLAYER_GROUP, false)
	PhysicsService:CollisionGroupSetCollidable(NPC_GROUP, NPC_GROUP, false)
end

local function tagPlayerPart(inst: Instance)
	if inst:IsA("BasePart") and inst.CollisionGroup == "Default" then
		inst.CollisionGroup = PLAYER_GROUP
	end
end

local function watchCharacter(character: Model)
	for _, d in character:GetDescendants() do
		tagPlayerPart(d)
	end
	character.DescendantAdded:Connect(tagPlayerPart)
end

local function watchPlayers()
	local function onPlayer(plr: Player)
		if plr.Character then
			watchCharacter(plr.Character)
		end
		plr.CharacterAdded:Connect(watchCharacter)
	end
	for _, plr in Players:GetPlayers() do
		onPlayer(plr)
	end
	Players.PlayerAdded:Connect(onPlayer)
end

-- NPC parts: own collision group, no touch, no query (except the root, which
-- must stay queryable while it collides with the floor).
local function makeGhostly(model: Model)
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.CollisionGroup = NPC_GROUP
			d.CanTouch = false
			if not d.CanCollide then
				d.CanQuery = false
			end
			d.CastShadow = d.Name ~= "HumanoidRootPart" and d.CastShadow
		end
	end
end

---------------------------------------------------------------------------
-- Outfit pieces (offsets are scale-1 studs, relative to the body part)
---------------------------------------------------------------------------

type Rig = RigBuilder.Rig

local function add(
	rig: Rig,
	bodyPart: string,
	name: string,
	size: Vector3,
	offset: CFrame,
	color: Color3,
	extra: { [string]: any }?
): BasePart
	local spec: { [string]: any } = { name = name, size = size, offset = offset, color = color }
	if extra then
		for k, v in extra do
			spec[k] = v
		end
	end
	return rig:add(bodyPart, spec :: any)
end

local BALL = { shape = Enum.PartType.Ball }

local function shoes(rig: Rig, color: Color3)
	for _, leg in { "Left Leg", "Right Leg" } do
		add(rig, leg, "Shoe", V(1.04, 0.4, 1.16), CFrame.new(0, -0.82, -0.06), color)
	end
end

local function sleeves(rig: Rig, color: Color3)
	for _, arm in { "Left Arm", "Right Arm" } do
		add(rig, arm, "Sleeve", V(1.04, 0.8, 1.04), CFrame.new(0, 0.62, 0), color)
	end
end

local function hair(rig: Rig, style: string, color: Color3)
	if style ~= "sides" then
		add(rig, "Head", "Hair", V(1.32, 0.34, 1.32), CFrame.new(0, 0.56, 0.02), color)
	end
	if style == "short" or style == "bun" or style == "pony" or style == "pigtails" then
		add(rig, "Head", "HairBack", V(1.3, 0.6, 0.3), CFrame.new(0, 0.3, 0.52), color)
	end
	if style == "long" then
		add(rig, "Head", "HairBack", V(1.3, 1.5, 0.32), CFrame.new(0, -0.05, 0.55), color)
		for _, x in { -0.62, 0.62 } do
			add(rig, "Head", "HairSide", V(0.18, 1.1, 0.9), CFrame.new(x, 0.05, 0.15), color)
		end
	elseif style == "bun" then
		add(rig, "Head", "Bun", V(0.75, 0.75, 0.75), CFrame.new(0, 0.78, 0.42), color, BALL)
	elseif style == "pony" then
		add(rig, "Head", "Ponytail", V(0.36, 1.0, 0.36), CFrame.new(0, 0, 0.8) * CFrame.Angles(0.35, 0, 0), color)
	elseif style == "pigtails" then
		for _, x in { -0.78, 0.78 } do
			add(rig, "Head", "Pigtail", V(0.55, 0.55, 0.55), CFrame.new(x, 0.2, 0.3), color, BALL)
		end
	elseif style == "curly" then
		add(rig, "Head", "Curls", V(1.5, 0.7, 1.5), CFrame.new(0, 0.5, 0.08), color, BALL)
	elseif style == "spiky" then
		for i = -1, 1 do
			add(
				rig,
				"Head",
				"Spike",
				V(0.35, 0.5, 0.35),
				CFrame.new(i * 0.4, 0.82, 0) * CFrame.Angles(0, 0, -i * 0.35),
				color
			)
		end
	elseif style == "sides" then
		for _, x in { -0.63, 0.63 } do
			add(rig, "Head", "HairSide", V(0.18, 0.5, 1.0), CFrame.new(x, 0.1, 0.15), color)
		end
		add(rig, "Head", "HairBack", V(1.3, 0.5, 0.25), CFrame.new(0, 0.05, 0.56), color)
	end
end

local function cap(rig: Rig, color: Color3, brim: Color3?)
	add(rig, "Head", "Cap", V(1.36, 0.42, 1.36), CFrame.new(0, 0.62, 0.02), color)
	add(rig, "Head", "Brim", V(1.2, 0.1, 0.7), CFrame.new(0, 0.46, -0.86), brim or color)
end

local function beanie(rig: Rig, color: Color3)
	add(rig, "Head", "Beanie", V(1.38, 0.55, 1.38), CFrame.new(0, 0.58, 0.02), color)
	add(rig, "Head", "Pompom", V(0.45, 0.45, 0.45), CFrame.new(0, 0.95, 0), C.White, BALL)
end

local function sunhat(rig: Rig, color: Color3, band: Color3)
	add(rig, "Head", "HatTop", V(1.3, 0.5, 1.3), CFrame.new(0, 0.7, 0), color)
	add(rig, "Head", "HatBrim", V(2.3, 0.1, 2.3), CFrame.new(0, 0.48, 0), color)
	add(rig, "Head", "HatBand", V(1.34, 0.16, 1.34), CFrame.new(0, 0.56, 0), band)
end

local function glasses(rig: Rig, color: Color3)
	add(rig, "Head", "Glasses", V(1.1, 0.12, 0.08), CFrame.new(0, 0.14, -0.66), color)
	for _, x in { -0.3, 0.3 } do
		add(rig, "Head", "Lens", V(0.38, 0.3, 0.06), CFrame.new(x, 0.1, -0.66), color, { transparency = 0.5 })
	end
end

local function bow(rig: Rig, color: Color3)
	for _, x in { -0.28, 0.28 } do
		add(rig, "Head", "Bow", V(0.4, 0.34, 0.16), CFrame.new(x, 0.72, 0.2) * CFrame.Angles(0, 0, x), color)
	end
end

local function skirt(rig: Rig, color: Color3)
	add(rig, "Torso", "Skirt", V(2.24, 0.75, 1.24), CFrame.new(0, -1.15, 0), color)
end

local function stripe(rig: Rig, color: Color3, y: number?)
	add(rig, "Torso", "Stripe", V(2.04, 0.36, 1.04), CFrame.new(0, y or 0.15, 0), color)
end

local function bib(rig: Rig, color: Color3)
	add(rig, "Torso", "Bib", V(1.3, 0.95, 1.04), CFrame.new(0, -0.45, 0), color)
	for _, x in { -0.55, 0.55 } do
		add(rig, "Torso", "Strap", V(0.25, 1.2, 1.04), CFrame.new(x, 0.35, 0), color)
	end
end

local function vest(rig: Rig, color: Color3)
	for _, x in { -0.65, 0.65 } do
		add(rig, "Torso", "Vest", V(0.72, 2.02, 1.06), CFrame.new(x, 0, 0), color)
	end
end

local function scarf(rig: Rig, color: Color3)
	add(rig, "Torso", "Scarf", V(1.5, 0.35, 1.2), CFrame.new(0, 0.95, 0), color)
	add(rig, "Torso", "ScarfEnd", V(0.35, 0.9, 0.12), CFrame.new(0.35, 0.45, -0.56), color)
end

local function backpack(rig: Rig, color: Color3)
	add(rig, "Torso", "Backpack", V(1.5, 1.5, 0.6), CFrame.new(0, 0.05, 0.8), color)
	add(rig, "Torso", "Pocket", V(1.0, 0.6, 0.2), CFrame.new(0, -0.3, 1.15), color:Lerp(C.White, 0.3))
end

local function purse(rig: Rig, color: Color3)
	add(rig, "Left Arm", "Bag", V(0.4, 0.8, 1.0), CFrame.new(-0.7, -0.6, 0), color)
end

local function cane(rig: Rig, color: Color3)
	add(rig, "Right Arm", "Cane", V(0.2, 2.1, 0.2), CFrame.new(0, -1.9, -0.25), color)
	add(rig, "Right Arm", "CaneTop", V(0.2, 0.2, 0.6), CFrame.new(0, -0.9, -0.1), color)
end

local function apron(rig: Rig, color: Color3)
	add(rig, "Torso", "Apron", V(1.7, 1.6, 0.1), CFrame.new(0, -0.5, -0.56), color)
	add(rig, "Torso", "ApronPocket", V(1.0, 0.4, 0.12), CFrame.new(0, -0.7, -0.58), color:Lerp(C.White, 0.4))
end

---------------------------------------------------------------------------
-- Townspeople
---------------------------------------------------------------------------

type PersonDef = {
	name: string,
	age: string, -- kid | teen | adult | elder
	skin: Color3,
	shirt: Color3,
	pants: Color3,
	shoes: Color3?,
	sleeves: boolean?, -- short sleeves (arms show skin)
	hair: { any }?, -- { style, color }
	dress: ((Rig) -> ())?,
	role: string,
	region: string?,
	start: string?,
	likesSit: number?,
	likesShop: number?,
	pos: Vector3?,
	face: Vector3?,
	group: string?,
}

local SCALE = { kid = 0.75, teen = 0.88, adult = 1, elder = 0.96 }
local SPEED = { kid = 8.5, teen = 8, adult = 7.5, elder = 5 }

-- Static spots (ground X/Z). Checked against Layout.ShotSightlines at runtime.
local SPOT = {
	BallA = V(79, 0, 18),
	BallB = V(95, 0, 18),
	Seller = V(-14, 0, 46),
	Musician = V(-46, 0, 6),
	GroupA = V(-38, 0, 52),
	GroupB = V(56, 0, 40),
	DanceA = V(37, 0, 7),
	DanceB = V(43, 0, 7),
	CheerW1 = V(-27, 0, -41),
	CheerW2 = V(-31, 0, -39.5),
	CheerE1 = V(28, 0, -40.5),
	Screen = V(Layout.Screen.position.X, 0, Layout.Screen.position.Z),
}

local PEOPLE: { PersonDef } = {
	-- Plaza walkers -------------------------------------------------------
	{
		name = "Mia",
		age = "kid",
		skin = P.Peach,
		shirt = P.Coral,
		pants = P.Denim,
		shoes = C.White,
		sleeves = true,
		hair = { "pigtails", P.HBrown },
		dress = function(r)
			bow(r, C.Gold)
		end,
		role = "wander",
		region = "plaza",
		start = "R1",
		likesShop = 0.35,
		likesSit = 0.1,
	},
	{
		name = "Theo",
		age = "kid",
		skin = P.Brown,
		shirt = P.Lime,
		pants = P.Navy,
		shoes = C.Red,
		sleeves = true,
		hair = { "curly", P.HDark },
		dress = function(r)
			backpack(r, C.Royal)
		end,
		role = "wander",
		region = "plaza",
		start = "PE1",
		likesShop = 0.2,
		likesSit = 0.15,
	},
	{
		name = "Rosa",
		age = "adult",
		skin = P.Warm,
		shirt = P.Teal,
		pants = P.Khaki,
		hair = { "long", P.HDark },
		dress = function(r)
			purse(r, P.Plum)
		end,
		role = "wander",
		region = "plaza",
		start = "PSW",
		likesShop = 0.35,
		likesSit = 0.2,
	},
	{
		name = "June",
		age = "elder",
		skin = P.Pale,
		shirt = P.Lilac,
		pants = P.Gray,
		hair = { "bun", P.HWhite },
		dress = function(r)
			glasses(r, P.Plum)
			skirt(r, P.Plum)
		end,
		role = "wander",
		region = "plaza",
		start = "R5",
		likesSit = 0.5,
		likesShop = 0.1,
	},
	{
		name = "Walt",
		age = "elder",
		skin = P.Tan,
		shirt = P.Cream,
		pants = P.Brownish,
		hair = { "sides", P.HGray },
		dress = function(r)
			vest(r, P.Forest)
			glasses(r, P.Shoe)
			cane(r, P.Brownish)
		end,
		role = "wander",
		region = "plaza",
		start = "PW2",
		likesSit = 0.5,
	},
	{
		name = "Leo",
		age = "kid",
		skin = P.Pale,
		shirt = P.Orange,
		pants = P.Denim,
		shoes = P.Navy,
		sleeves = true,
		hair = { "spiky", P.HRed },
		dress = function(r)
			cap(r, C.Royal, C.Gold)
		end,
		role = "wander",
		region = "plaza",
		start = "R6",
		likesShop = 0.6,
	},
	{
		name = "Ana",
		age = "adult",
		skin = P.Deep,
		shirt = P.Mustard,
		pants = P.Navy,
		hair = { "pony", P.HDark },
		dress = function(r)
			stripe(r, C.White)
		end,
		role = "wander",
		region = "plaza",
		start = "PE3",
		likesShop = 0.55,
		likesSit = 0.1,
	},

	-- Town walkers (sidewalks + crosswalk) ---------------------------------
	{
		name = "Nora",
		age = "adult",
		skin = P.Peach,
		shirt = P.Pink,
		pants = P.Denim,
		hair = { "short", P.HBlond },
		dress = function(r)
			scarf(r, P.Sky)
		end,
		role = "wander",
		region = "town",
		start = "CN",
		likesSit = 0.1,
	},
	{
		name = "Sam",
		age = "teen",
		skin = P.Warm,
		shirt = P.Navy,
		pants = P.Khaki,
		shoes = C.White,
		sleeves = true,
		hair = { "short", P.HBrown },
		dress = function(r)
			beanie(r, P.Orange)
			backpack(r, P.Lime)
		end,
		role = "wander",
		region = "town",
		start = "NE",
	},
	{
		name = "Pat",
		age = "adult",
		skin = P.Tan,
		shirt = P.Mail,
		pants = P.Navy,
		sleeves = true,
		hair = { "short", P.HDark },
		dress = function(r)
			cap(r, P.Mail, P.Navy)
			add(r, "Torso", "MailBag", V(0.6, 1.1, 1.3), CFrame.new(1.3, -0.7, 0), P.Brownish)
			add(
				r,
				"Torso",
				"BagStrap",
				V(0.22, 2.6, 1.06),
				CFrame.new(0, 0, 0) * CFrame.Angles(0, 0, math.rad(38)),
				P.Brownish
			)
			add(r, "Right Arm", "Letter", V(0.1, 0.6, 0.9), CFrame.new(0.2, -1.0, -0.3), C.White)
		end,
		role = "mail",
	},
	{
		name = "Dev",
		age = "adult",
		skin = P.Brown,
		shirt = P.Forest,
		pants = P.Gray,
		hair = { "curly", P.HDark },
		dress = function(r)
			stripe(r, P.Mint, -0.3)
		end,
		role = "dog",
	},

	-- Gym path walkers -----------------------------------------------------
	{
		name = "Ivy",
		age = "kid",
		skin = P.Warm,
		shirt = P.Sky,
		pants = P.Pink,
		shoes = C.White,
		sleeves = true,
		hair = { "pony", P.HBrown },
		dress = function(r)
			skirt(r, P.Pink)
		end,
		role = "wander",
		region = "gym",
		start = "GP0",
		likesSit = 0.15,
	},
	{
		name = "Omar",
		age = "adult",
		skin = P.Tan,
		shirt = C.Red,
		pants = P.Navy,
		hair = { "short", P.HDark },
		dress = function(r)
			glasses(r, P.Shoe)
		end,
		role = "wander",
		region = "gym",
		start = "GP2",
		likesSit = 0.35,
	},

	-- Static: ball kids, swing, bench, groups, cheering, seller, busker, dancers
	{
		name = "Kit",
		age = "kid",
		skin = P.Peach,
		shirt = C.Gold,
		pants = P.Denim,
		shoes = C.Red,
		sleeves = true,
		hair = { "short", P.HBlond },
		dress = function(r)
			cap(r, C.Red)
		end,
		role = "ball",
		group = "A",
		pos = SPOT.BallA,
		face = SPOT.BallB,
	},
	{
		name = "Bo",
		age = "kid",
		skin = P.Deep,
		shirt = P.Mint,
		pants = P.Navy,
		shoes = C.White,
		sleeves = true,
		hair = { "curly", P.HDark },
		role = "ball",
		group = "B",
		pos = SPOT.BallB,
		face = SPOT.BallA,
	},
	{
		name = "Lulu",
		age = "kid",
		skin = P.Pale,
		shirt = P.Lilac,
		pants = P.Lilac,
		shoes = P.Pink,
		sleeves = true,
		hair = { "long", P.HRed },
		dress = function(r)
			bib(r, P.Pink)
			bow(r, P.Pink)
		end,
		role = "swing",
	},
	{
		name = "Gus",
		age = "elder",
		skin = P.Brown,
		shirt = P.Sky,
		pants = P.Khaki,
		hair = { "sides", P.HWhite },
		dress = function(r)
			sunhat(r, P.Cream, C.Royal)
		end,
		role = "benchsit",
	},
	{
		name = "Hana",
		age = "adult",
		skin = P.Pale,
		shirt = P.Mint,
		pants = P.Navy,
		hair = { "bun", P.HDark },
		dress = function(r)
			purse(r, C.Gold)
		end,
		role = "group",
		pos = SPOT.GroupA + V(-1.8, 0, 0),
		face = SPOT.GroupA,
	},
	{
		name = "Raj",
		age = "adult",
		skin = P.Warm,
		shirt = P.Orange,
		pants = P.Denim,
		hair = { "short", P.HDark },
		dress = function(r)
			stripe(r, P.Cream, 0.5)
		end,
		role = "group",
		pos = SPOT.GroupA + V(1.8, 0, 0.4),
		face = SPOT.GroupA,
	},
	{
		name = "Tess",
		age = "elder",
		skin = P.Peach,
		shirt = P.Pink,
		pants = P.Gray,
		hair = { "curly", P.HGray },
		dress = function(r)
			glasses(r, C.Royal)
			scarf(r, P.Lilac)
		end,
		role = "group",
		pos = SPOT.GroupB + V(-1.6, 0, -1.2),
		face = SPOT.GroupB,
	},
	{
		name = "Milo",
		age = "kid",
		skin = P.Peach,
		shirt = C.Royal,
		pants = P.Khaki,
		shoes = C.Gold,
		sleeves = true,
		hair = { "short", P.HBlond },
		dress = function(r)
			stripe(r, C.Gold)
		end,
		role = "group",
		pos = SPOT.GroupB + V(1.4, 0, 0.6),
		face = SPOT.GroupB,
	},
	{
		name = "Zed",
		age = "kid",
		skin = P.Tan,
		shirt = C.Red,
		pants = P.Navy,
		shoes = C.White,
		sleeves = true,
		hair = { "spiky", P.HDark },
		role = "cheer",
		pos = SPOT.CheerW1,
		face = SPOT.Screen,
	},
	{
		name = "Dee",
		age = "adult",
		skin = P.Deep,
		shirt = P.Lime,
		pants = P.Denim,
		hair = { "pony", P.HDark },
		dress = function(r)
			cap(r, C.Gold, C.Royal)
		end,
		role = "cheer",
		pos = SPOT.CheerW2,
		face = SPOT.Screen,
	},
	{
		name = "Poppy",
		age = "kid",
		skin = P.Peach,
		shirt = P.Pink,
		pants = P.Lilac,
		shoes = C.Gold,
		sleeves = true,
		hair = { "pigtails", P.HBlond },
		role = "cheer",
		pos = SPOT.CheerE1,
		face = SPOT.Screen,
	},
	{
		name = "Benny",
		age = "adult",
		skin = P.Warm,
		shirt = C.White,
		pants = P.Navy,
		hair = { "short", P.HBrown },
		dress = function(r)
			apron(r, C.Red)
			cap(r, C.Red, C.White)
		end,
		role = "seller",
		pos = SPOT.Seller,
		face = Layout.Spawn,
	},
	{
		name = "Juno",
		age = "adult",
		skin = P.Pale,
		shirt = P.Plum,
		pants = P.Denim,
		hair = { "long", P.HBlond },
		dress = function(r)
			beanie(r, P.Mustard)
		end,
		role = "musician",
		pos = SPOT.Musician,
		face = V(0, 0, 6),
	},
	{
		name = "Pip",
		age = "kid",
		skin = P.Brown,
		shirt = P.Orange,
		pants = P.Teal,
		shoes = C.White,
		sleeves = true,
		hair = { "pigtails", P.HDark },
		role = "dance",
		pos = SPOT.DanceA,
		face = V(37, 0, 30),
	},
	{
		name = "Remy",
		age = "kid",
		skin = P.Pale,
		shirt = P.Teal,
		pants = P.Navy,
		shoes = C.Red,
		sleeves = true,
		hair = { "spiky", P.HBrown },
		dress = function(r)
			cap(r, P.Lime)
		end,
		role = "dance",
		pos = SPOT.DanceB,
		face = V(43, 0, 30),
	},
}

---------------------------------------------------------------------------
-- Waypoint graph
---------------------------------------------------------------------------

local NODES: { [string]: Vector3 } = {
	-- Ring round the fountain (fountain rim radius 9).
	R0 = V(0, 0, 18),
	R1 = V(12.7, 0, 12.7),
	R2 = V(18, 0, 0),
	R3 = V(12.7, 0, -12.7),
	R4 = V(0, 0, -18),
	R5 = V(-12.7, 0, -12.7),
	R6 = V(-18, 0, 0),
	R7 = V(-12.7, 0, 12.7),
	-- Between the spawn pad and the code kiosk.
	SG = V(8, 0, 31),
	-- Plaza promenade (big loop just inside the plaza edge).
	PSC = V(12, 0, 58),
	PSE = V(48, 0, 58),
	PE1 = V(48, 0, 30),
	PE2 = V(48, 0, 10),
	PE3 = V(46, 0, -34),
	PNE = V(36, 0, -46),
	PN = V(0, 0, -48),
	PNW = V(-36, 0, -46),
	PW1 = V(-48, 0, -38),
	PW2 = V(-50, 0, -2),
	PSW = V(-50, 0, 58),
	-- Gym path.
	GP0 = V(60, 0, -3),
	GPM0 = V(87, 0, -3),
	GP1 = V(114, 0, -3),
	GP2 = V(114, 0, 3),
	GPM1 = V(87, 0, 3),
	GP3 = V(60, 0, 3),
	-- Street: walkway, north sidewalk, crosswalk, south sidewalk.
	W0 = V(3, 0, 62),
	-- Curb waiting spots sit just beside the zebra (and outside the PlazaWide
	-- camera line); the crossing itself walks over the bars at x = 4.5.
	CN = V(7, 0, 72),
	CS = V(7, 0, 88),
	NW = V(-115, 0, 72),
	NE = V(115, 0, 72),
	SW = V(-115, 0, 88),
	SE = V(115, 0, 88),
}

local CROSS_EDGE = { CN = "CS", CS = "CN" }

local EDGES = {
	{ "R0", "R1" },
	{ "R1", "R2" },
	{ "R2", "R3" },
	{ "R3", "R4" },
	{ "R4", "R5" },
	{ "R5", "R6" },
	{ "R6", "R7" },
	{ "R7", "R0" },
	{ "R1", "SG" },
	{ "SG", "PSC" },
	{ "PSC", "PSE" },
	{ "PSE", "PE1" },
	{ "PE1", "PE2" },
	{ "PE2", "PE3" },
	{ "PE3", "PNE" },
	{ "PNE", "PN" },
	{ "PN", "PNW" },
	{ "PNW", "PW1" },
	{ "PW1", "PW2" },
	{ "PW2", "PSW" },
	{ "PSW", "PSC" },
	{ "R6", "PW2" },
	{ "R3", "PE3" },
	{ "R2", "GP3" },
	{ "PE2", "GP3" },
	{ "GP0", "GPM0" },
	{ "GPM0", "GP1" },
	{ "GP1", "GP2" },
	{ "GP2", "GPM1" },
	{ "GPM1", "GP3" },
	{ "GP3", "GP0" },
	{ "PSC", "W0" },
	{ "W0", "CN" },
	{ "CN", "NW" },
	{ "CN", "NE" },
	{ "CN", "CS" },
	{ "CS", "SW" },
	{ "CS", "SE" },
}

local REGIONS: { [string]: { [string]: boolean } } = {}
do
	local plaza = {}
	for _, n in { "R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "SG" } do
		plaza[n] = true
	end
	for _, n in { "PSC", "PSE", "PE1", "PE2", "PE3", "PNE", "PN", "PNW", "PW1", "PW2", "PSW" } do
		plaza[n] = true
	end
	local town = table.clone(plaza)
	for _, n in { "W0", "CN", "CS", "NW", "NE", "SW", "SE" } do
		town[n] = true
	end
	-- Town walkers mostly stay on the streets and the outer promenade.
	for _, n in { "R0", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "SG" } do
		town[n] = nil
	end
	local gym = {}
	for _, n in { "R2", "PE2", "GP0", "GPM0", "GP1", "GP2", "GPM1", "GP3" } do
		gym[n] = true
	end
	REGIONS.plaza = plaza
	REGIONS.town = town
	REGIONS.gym = gym
end

local adjacency: { [string]: { string } } = {}
local nodeInSight: { [string]: boolean } = {}

local function buildGraph()
	for name in NODES do
		adjacency[name] = {}
		nodeInSight[name] = inSightline(NODES[name], 1.5)
	end
	for _, e in EDGES do
		local a, b = e[1], e[2]
		if CROSS_EDGE[a] ~= b and not clearLine(NODES[a], NODES[b]) then
			warn(string.format("[Life] waypoint edge %s-%s looks blocked; skipped", a, b))
			continue
		end
		table.insert(adjacency[a], b)
		table.insert(adjacency[b], a)
	end
end

---------------------------------------------------------------------------
-- Seats and queues (found from Decor at runtime)
---------------------------------------------------------------------------

type SeatInfo = {
	seat: Seat,
	approach: Vector3,
	node: string?,
	taken: any?,
	reserved: boolean?,
}

type Queue = {
	name: string,
	shop: Vector3,
	slots: { Vector3 },
	members: { any },
	node: string?,
}

local seats: { SeatInfo } = {}
local queues: { Queue } = {}

local function nearestNode(pos: Vector3, maxDist: number, filter: ((string) -> boolean)?): string?
	local best, bestD = nil, maxDist
	for name, p in NODES do
		if filter and not filter(name) then
			continue
		end
		local d = flatDist(p, pos)
		if d < bestD and #adjacency[name] > 0 and clearLine(p, pos) then
			best, bestD = name, d
		end
	end
	return best
end

local function findSeats()
	local decor = workspace:FindFirstChild("BrightvilleDecor")
	local world = workspace:FindFirstChild("Brightville")
	for _, container in { decor, world } do
		if not container then
			continue
		end
		for _, d in container:GetDescendants() do
			if not d:IsA("Seat") then
				continue
			end
			local seat = d :: Seat
			local front = flat(seat.CFrame.LookVector)
			if front.Magnitude < 0.1 then
				continue
			end
			local approach = flat(seat.Position) + front.Unit * 2.3
			local info: SeatInfo = { seat = seat, approach = approach }
			local parentName = seat.Parent and seat.Parent.Name or ""
			if parentName == "SwingSet" or inSightline(seat.Position, 1) or inSightline(approach, 1) then
				info.reserved = true -- swings are for Lulu; nobody sits in a camera line
			end
			table.insert(seats, info)
		end
	end
end

local function findQueues()
	local decor = workspace:FindFirstChild("BrightvilleDecor")
	if not decor then
		return
	end
	local FRONT = { stall = 4.4, iceCreamCart = 3.6, snackCart = 3.6 }
	local MODEL = { stall = "MarketStall", iceCreamCart = "IceCreamCart", snackCart = "SnackCart" }
	for _, p in Decor.PLACEMENTS or {} do
		local front = FRONT[p.kind]
		if not front or not p.at or not p.faceTo then
			continue
		end
		-- Only if Decor really built it (it skips overlapping entries).
		local built = false
		for _, m in decor:GetChildren() do
			if m:IsA("Model") and m.Name == MODEL[p.kind] then
				local cf = m:GetBoundingBox()
				if flatDist(cf.Position, p.at) < 5 then
					built = true
					break
				end
			end
		end
		if not built then
			continue
		end
		local dir = flat(p.faceTo - p.at)
		if dir.Magnitude < 0.1 then
			continue
		end
		dir = dir.Unit
		local slots = {}
		for k = 1, 3 do
			local s = flat(p.at) + dir * (front + 2.5 * (k - 1))
			if inSightline(s, 1) then
				break
			end
			table.insert(slots, s)
		end
		if #slots >= 2 then
			table.insert(queues, {
				name = p.name or p.kind,
				shop = flat(p.at),
				slots = slots,
				members = {},
			})
		end
	end
end

local function attachActivities()
	for _, info in seats do
		if not info.reserved then
			info.node = nearestNode(info.approach, SEAT_RADIUS)
		end
	end
	for _, q in queues do
		q.node = nearestNode(q.slots[#q.slots], SEAT_RADIUS)
	end
end

---------------------------------------------------------------------------
-- Traffic (state on the server, rendering on the client)
---------------------------------------------------------------------------

local R = Layout.Road
local TRAFFIC = {
	turn = 330, -- U-turn x (well past the houses, out of the main shots)
	radius = (R.width / 2) / 2, -- lanes are 6 apart -> U-turn radius 3
	laneE = R.z + R.width / 4, -- eastbound (+X) lane, south half
	laneW = R.z - R.width / 4, -- westbound (-X) lane, north half
	roadZ = R.z,
	y = 0.12, -- road top
}
local STRAIGHT = TRAFFIC.turn * 2
local ARC = math.pi * TRAFFIC.radius
local LOOP = 2 * STRAIGHT + 2 * ARC
local STOP_FRONT = TRAFFIC.turn - (R.crosswalkWidth / 2 + 2) -- front bumper stops 2 studs before the bars
local STOP_LINES = { STOP_FRONT, STRAIGHT + ARC + STOP_FRONT }
local CROSS_ZONE_X = R.crosswalkWidth / 2 + 4
local CROSS_ZONE_Z = { R.z - R.width / 2 - R.sidewalk - 10, R.z + R.width / 2 + R.sidewalk + 4 }

local function poseAt(s: number): (CFrame, boolean)
	local t = TRAFFIC
	s = s % LOOP
	if s < STRAIGHT then
		local p = V(-t.turn + s, t.y, t.laneE)
		return CFrame.lookAt(p, p + V(1, 0, 0)), true
	end
	s -= STRAIGHT
	if s < ARC then
		local a = s / t.radius
		local p = V(t.turn + t.radius * math.sin(a), t.y, t.roadZ + t.radius * math.cos(a))
		return CFrame.lookAt(p, p + V(math.cos(a), 0, -math.sin(a))), false
	end
	s -= ARC
	if s < STRAIGHT then
		local p = V(t.turn - s, t.y, t.laneW)
		return CFrame.lookAt(p, p + V(-1, 0, 0)), true
	end
	s -= STRAIGHT
	local a = s / t.radius
	local p = V(-t.turn - t.radius * math.sin(a), t.y, t.roadZ - t.radius * math.cos(a))
	return CFrame.lookAt(p, p + V(-math.cos(a), 0, math.sin(a))), false
end

type Vehicle = {
	model: Model,
	s: number,
	v: number,
	cruise: number,
	len: number,
	sentV: number,
	sentT: number,
}

local vehicles: { Vehicle } = {}
local t0 = 0

local function vpart(
	m: Model,
	root: BasePart,
	name: string,
	size: Vector3,
	at: CFrame,
	color: Color3,
	opts: { [string]: any }?
): BasePart
	local o = opts or {}
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = root.CFrame * at
	part.Color = color
	part.Material = o.material or Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	if o.shape then
		part.Shape = o.shape
	end
	if o.transparency then
		part.Transparency = o.transparency
	end
	part.Anchored = true
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = o.shadow ~= false
	if o.spin then
		part:SetAttribute("Spin", o.spin) -- wheel radius; the client spins it
	end
	part.Parent = m
	return part
end

local function wheels(m: Model, root: BasePart, x: number, zs: { number }, radius: number)
	for _, z in zs do
		for _, side in { -1, 1 } do
			local at = CFrame.new(side * x, radius, z)
			vpart(m, root, "Wheel", V(0.8, radius * 2, radius * 2), at, P.Tire, {
				shape = Enum.PartType.Cylinder,
				spin = radius,
			})
			vpart(m, root, "Hub", V(0.84, 0.35, radius * 1.6), at, C.White, { spin = radius, shadow = false })
		end
	end
end

local function lights(m: Model, root: BasePart, x: number, y: number, halfLen: number)
	for _, side in { -1, 1 } do
		vpart(m, root, "Headlight", V(0.8, 0.5, 0.15), CFrame.new(side * x, y, -halfLen - 0.03), rgb(255, 246, 200), {
			material = Enum.Material.Neon,
			shadow = false,
		})
		vpart(m, root, "Taillight", V(0.7, 0.45, 0.15), CFrame.new(side * x, y, halfLen + 0.03), C.Red, {
			material = Enum.Material.Neon,
			shadow = false,
		})
	end
end

local function label(part: BasePart, face: Enum.NormalId, text: string, color: Color3, bg: Color3?)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.CanvasSize = Vector2.new(400, 100)
	gui.LightInfluence = 0
	gui.Parent = part
	local t = Instance.new("TextLabel")
	t.Size = UDim2.fromScale(1, 1)
	t.BackgroundTransparency = if bg then 0 else 1
	t.BackgroundColor3 = bg or C.White
	t.Text = text
	t.TextColor3 = color
	t.TextScaled = true
	t.Font = Enum.Font.FredokaOne
	t.Parent = gui
end

local function buildCar(parent: Instance, cf: CFrame, color: Color3, roof: Color3): (Model, number)
	local m = Instance.new("Model")
	m.Name = "Car"
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = V(1, 0.2, 1)
	root.CFrame = cf
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide = false
	root.CanTouch = false
	root.CanQuery = false
	root.Parent = m
	m.PrimaryPart = root
	vpart(m, root, "Body", V(4.2, 1.5, 8), CFrame.new(0, 1.65, 0), color)
	vpart(m, root, "Cabin", V(3.6, 1.4, 4.2), CFrame.new(0, 3.1, 0.5), color)
	vpart(m, root, "Windshield", V(3.4, 1.1, 0.15), CFrame.new(0, 3.15, -1.65), P.Glass, { transparency = 0.15 })
	vpart(m, root, "RearWindow", V(3.4, 1.0, 0.15), CFrame.new(0, 3.15, 2.65), P.Glass, { transparency = 0.15 })
	vpart(m, root, "SideWindows", V(3.66, 0.9, 3.4), CFrame.new(0, 3.2, 0.5), P.Glass, { transparency = 0.15 })
	vpart(m, root, "Roof", V(3.8, 0.25, 4.4), CFrame.new(0, 3.9, 0.5), roof)
	for _, z in { -4.05, 4.05 } do
		vpart(m, root, "Bumper", V(4.3, 0.5, 0.4), CFrame.new(0, 1.0, z), P.Gray)
	end
	lights(m, root, 1.4, 1.85, 4)
	wheels(m, root, 2.0, { -2.6, 2.6 }, 0.9)
	m.Parent = parent
	return m, 8
end

local function buildBus(parent: Instance, cf: CFrame): (Model, number)
	local m = Instance.new("Model")
	m.Name = "Bus"
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = V(1, 0.2, 1)
	root.CFrame = cf
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide = false
	root.CanTouch = false
	root.CanQuery = false
	root.Parent = m
	m.PrimaryPart = root
	local body = vpart(m, root, "Body", V(4.6, 4.2, 14), CFrame.new(0, 3.1, 0), P.Teal)
	label(body, Enum.NormalId.Left, "BRIGHTVILLE BUS", C.White)
	label(body, Enum.NormalId.Right, "BRIGHTVILLE BUS", C.White)
	vpart(m, root, "Windows", V(4.66, 1.3, 10.5), CFrame.new(0, 4.0, 0.8), P.Glass, { transparency = 0.15 })
	vpart(m, root, "Windshield", V(4.2, 1.9, 0.15), CFrame.new(0, 3.7, -7.03), P.Glass, { transparency = 0.15 })
	vpart(m, root, "Roof", V(4.4, 0.3, 13.4), CFrame.new(0, 5.35, 0), C.White)
	vpart(m, root, "Stripe", V(4.68, 0.4, 14.02), CFrame.new(0, 1.7, 0), C.Gold)
	local sign = vpart(m, root, "Sign", V(3.2, 0.7, 0.15), CFrame.new(0, 4.95, -7.06), C.Dark)
	label(sign, Enum.NormalId.Front, "PLAZA", C.Gold)
	vpart(m, root, "Door", V(0.12, 2.8, 1.8), CFrame.new(2.33, 2.5, -5), P.Glass, { transparency = 0.3 })
	for _, z in { -7.05, 7.05 } do
		vpart(m, root, "Bumper", V(4.7, 0.5, 0.4), CFrame.new(0, 1.1, z), P.Gray)
	end
	lights(m, root, 1.6, 1.9, 7)
	wheels(m, root, 2.2, { -4.6, 4.4 }, 1.1)
	m.Parent = parent
	return m, 14
end

local function buildIceCreamTruck(parent: Instance, cf: CFrame): (Model, number)
	local m = Instance.new("Model")
	m.Name = "IceCreamTruck"
	local root = Instance.new("Part")
	root.Name = "Root"
	root.Size = V(1, 0.2, 1)
	root.CFrame = cf
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide = false
	root.CanTouch = false
	root.CanQuery = false
	root.Parent = m
	m.PrimaryPart = root
	vpart(m, root, "Cab", V(4.4, 3.0, 3.4), CFrame.new(0, 2.4, -3.3), P.Pink)
	vpart(m, root, "Windshield", V(4.0, 1.2, 0.15), CFrame.new(0, 3.2, -5.03), P.Glass, { transparency = 0.15 })
	local box = vpart(m, root, "Box", V(4.4, 4.2, 6.6), CFrame.new(0, 3.0, 1.7), C.White)
	label(box, Enum.NormalId.Left, "SUNNY SCOOPS", P.Pink)
	vpart(m, root, "Window", V(0.12, 1.6, 3.4), CFrame.new(2.23, 3.4, 1.7), P.Glass, { transparency = 0.2 })
	vpart(m, root, "Awning", V(0.9, 0.15, 3.9), CFrame.new(2.6, 4.4, 1.7) * CFrame.Angles(0, 0, math.rad(-12)), P.Pink)
	vpart(m, root, "Band", V(4.46, 0.5, 6.64), CFrame.new(0, 1.6, 1.7), P.Mint)
	vpart(m, root, "Cone", V(1.1, 1.5, 1.1), CFrame.new(0, 5.85, 1.7), C.Wood)
	vpart(m, root, "Scoop", V(2.0, 2.0, 2.0), CFrame.new(0, 7.1, 1.7), P.Pink, { shape = Enum.PartType.Ball })
	vpart(m, root, "Cherry", V(0.6, 0.6, 0.6), CFrame.new(0, 8.2, 1.7), C.Red, { shape = Enum.PartType.Ball })
	for _, z in { -5.05, 5.05 } do
		vpart(m, root, "Bumper", V(4.5, 0.5, 0.4), CFrame.new(0, 1.0, z), P.Gray)
	end
	lights(m, root, 1.5, 2.0, 5)
	wheels(m, root, 2.1, { -3.4, 3.4 }, 0.9)
	m.Parent = parent
	return m, 10
end

local function buildTraffic(root: Instance)
	local folder = newFolder(root, "Traffic")
	for k, v in TRAFFIC do
		folder:SetAttribute(k, v)
	end
	local specs = {
		{ kind = "car", color = C.Red, roof = C.White, cruise = 18 },
		{ kind = "bus", cruise = 13 },
		{ kind = "car", color = P.Sky, roof = C.Gold, cruise = 17 },
		{ kind = "icecream", cruise = 12 },
		{ kind = "car", color = P.Lime, roof = C.White, cruise = 19 },
		{ kind = "car", color = P.Lilac, roof = P.Pink, cruise = 16 },
	}
	for i, spec in specs do
		local s = LOOP * (i - 1) / #specs + 40
		local cf = poseAt(s)
		local model, len
		if spec.kind == "bus" then
			model, len = buildBus(folder, cf)
		elseif spec.kind == "icecream" then
			model, len = buildIceCreamTruck(folder, cf)
		else
			model, len = buildCar(folder, cf, spec.color, spec.roof)
		end
		model.Name = string.format("%s%d", model.Name, i)
		local n = 0
		for _, d in model:GetDescendants() do
			if d:IsA("BasePart") then
				n += 1
			end
		end
		model:SetAttribute("Parts", n)
		table.insert(vehicles, {
			model = model,
			s = s,
			v = spec.cruise,
			cruise = spec.cruise,
			len = len,
			sentV = -1,
			sentT = -math.huge,
		})
	end
end

-- Signed distance along the loop from b to a (a ahead of b -> positive).
local function loopDelta(a: number, b: number): number
	local d = (a - b) % LOOP
	if d > LOOP / 2 then
		d -= LOOP
	end
	return d
end

local function inCrossZone(p: Vector3): boolean
	return math.abs(p.X) < CROSS_ZONE_X and p.Z > CROSS_ZONE_Z[1] and p.Z < CROSS_ZONE_Z[2]
end

-- True when no vehicle is on, or about to roll onto, the crosswalk.
local function crosswalkClear(): boolean
	for _, v in vehicles do
		local cf, straight = poseAt(v.s)
		if straight then
			local half = v.len / 2
			if math.abs(cf.Position.X) < R.crosswalkWidth / 2 + 1 + half then
				return false
			end
		end
		for _, stop in STOP_LINES do
			local d = loopDelta(stop, v.s + v.len / 2)
			if d > -3 and d < 8 and v.v > 1.5 then
				return false
			end
		end
	end
	return true
end

local function updateTraffic(dt: number, busyCrossing: boolean, playerPos: { Vector3 }, nowRel: number)
	for i, v in vehicles do
		local target = v.cruise
		-- Keep a gap to the vehicle ahead.
		for j, o in vehicles do
			if i ~= j then
				local gap = loopDelta(o.s, v.s) - (v.len + o.len) / 2
				if gap > 0 and gap < 16 then
					target = math.min(target, math.max(0, (gap - 4) * 1.5))
				end
			end
		end
		-- Stop at the crosswalk when anyone is near it.
		if busyCrossing then
			for _, stop in STOP_LINES do
				local d = loopDelta(stop, v.s + v.len / 2)
				if d > -3 and d < 32 then
					target = math.min(target, math.max(0, d - 0.5) * 1.2)
				end
			end
		end
		-- Stop for anyone standing in the lane ahead.
		local cf, straight = poseAt(v.s)
		if straight then
			local look = cf.LookVector
			for _, p in playerPos do
				local rel = p - cf.Position
				local ahead = rel:Dot(look) - v.len / 2
				local side = math.abs(rel:Dot(cf.RightVector))
				if side < 3.6 and ahead > -1 and ahead < 18 then
					target = math.min(target, math.max(0, ahead - 5) * 1.2)
				end
			end
		end
		local accel = if target > v.v then 6 else 22
		v.v += math.clamp(target - v.v, -accel * dt, accel * dt)
		if v.v < 0.05 and target < 0.05 then
			v.v = 0
		end
		v.s = (v.s + v.v * dt) % LOOP
		-- Publish (s, v, time) when the speed changes or once a second.
		if math.abs(v.v - v.sentV) > 0.01 or nowRel - v.sentT > 1 then
			v.sentV = v.v
			v.sentT = nowRel
			v.model:SetAttribute("State", V(v.s, v.v, nowRel % 1000))
		end
	end
end

---------------------------------------------------------------------------
-- Agents
---------------------------------------------------------------------------

type PathPoint = { pos: Vector3, cross: boolean? }

type Agent = {
	def: PersonDef,
	model: Model,
	humanoid: Humanoid,
	root: BasePart,
	scale: number,
	role: string,
	state: string,
	timer: number,
	gestureT: number,
	gn: number,
	-- walking
	path: { PathPoint },
	onArrive: ((any) -> ())?,
	moveT: number,
	best: number,
	stuckT: number,
	jumped: boolean,
	crossOK: boolean,
	node: string?,
	nextNode: string?,
	prev: string?,
	region: { [string]: boolean }?,
	-- activities
	seat: SeatInfo?,
	queue: Queue?,
	serveT: number?,
	-- static roles
	home: CFrame?,
	standCF: CFrame?,
	clearT: number,
	-- mail route
	route: { PathPoint }?,
	routeI: number,
	routeDir: number,
}

local agents: { Agent } = {}
local paused = false

local function setPose(a: Agent, pose: string)
	if a.model:GetAttribute("Pose") ~= pose then
		a.model:SetAttribute("Pose", pose)
	end
end

local function gesture(a: Agent, name: string)
	a.gn += 1
	a.model:SetAttribute("Gesture", name)
	a.model:SetAttribute("GestureN", a.gn)
end

local function setOwner(a: Agent)
	if not a.root.Anchored and a.root:IsDescendantOf(workspace) then
		pcall(function()
			a.root:SetNetworkOwner(nil)
		end)
	end
end

-- Root CFrame for a person standing on the ground at `pos`, facing `face`.
local function standingCF(pos: Vector3, face: Vector3?, scale: number): CFrame
	local y = groundY(pos.X, pos.Z) + 3 * scale
	local p = V(pos.X, y, pos.Z)
	if face and flatDist(face, pos) > 0.05 then
		return CFrame.lookAt(p, V(face.X, y, face.Z))
	end
	return CFrame.new(p)
end

local function seatCF(info: SeatInfo, scale: number): CFrame
	local seat = info.seat
	return seat.CFrame * CFrame.new(0, seat.Size.Y / 2 + 1.5 * scale, 0)
end

local function buildPerson(def: PersonDef, cf: CFrame, parent: Instance): Agent
	local scale = SCALE[def.age] or 1
	local arms = if def.sleeves then def.skin else def.shirt
	local rig = RigBuilder.new(def.name, cf, {
		scale = scale,
		colors = {
			head = def.skin,
			torso = def.shirt,
			leftArm = arms,
			rightArm = arms,
			leftLeg = def.pants,
			rightLeg = def.pants,
		},
	})
	if def.sleeves then
		sleeves(rig, def.shirt)
	end
	shoes(rig, def.shoes or P.Shoe)
	if def.hair then
		hair(rig, def.hair[1], def.hair[2])
	end
	if def.dress then
		def.dress(rig)
	end
	local model = rig.model
	local hum = rig.humanoid
	hum.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
	hum.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	hum.WalkSpeed = SPEED[def.age] or 7
	for _, st in
		{
			Enum.HumanoidStateType.Climbing,
			Enum.HumanoidStateType.Swimming,
			Enum.HumanoidStateType.FallingDown,
			Enum.HumanoidStateType.Ragdoll,
			Enum.HumanoidStateType.Seated,
			Enum.HumanoidStateType.PlatformStanding,
			Enum.HumanoidStateType.Flying,
			Enum.HumanoidStateType.Dead,
		}
	do
		hum:SetStateEnabled(st, false)
	end
	model:SetAttribute("LifeRole", def.role)
	model:SetAttribute("Scale", scale)
	model:SetAttribute("Pose", "")
	model:SetAttribute("GestureN", 0)
	local agent: Agent = {
		def = def,
		model = model,
		humanoid = hum,
		root = rig.root,
		scale = scale,
		role = def.role,
		state = "idle",
		timer = 0,
		gestureT = rng:NextNumber(2, 8),
		gn = 0,
		path = {},
		moveT = 0,
		best = math.huge,
		stuckT = 0,
		jumped = false,
		crossOK = false,
		clearT = 0,
		routeI = 1,
		routeDir = 1,
	}
	agent.model.Parent = parent
	return agent
end

-- The block dog: welded to Dev's root, so it trots along at his side.
local function addDog(a: Agent)
	local root = a.root
	local s = a.scale
	local base = root.CFrame * CFrame.new(1.9 * s, -3 * s, -0.8 * s)
	local coat = rgb(214, 164, 100)
	local dark = rgb(120, 82, 52)
	local m = Instance.new("Model")
	m.Name = "BlockDog"
	local function piece(name: string, size: Vector3, at: CFrame, color: Color3, shape: Enum.PartType?): BasePart
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size
		p.CFrame = base * at
		p.Color = color
		p.Material = Enum.Material.SmoothPlastic
		p.TopSurface = Enum.SurfaceType.Smooth
		p.BottomSurface = Enum.SurfaceType.Smooth
		if shape then
			p.Shape = shape
		end
		p.Anchored = false
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.Massless = true
		p.Parent = m
		local w = Instance.new("WeldConstraint")
		w.Part0 = root
		w.Part1 = p
		w.Parent = p
		return p
	end
	piece("Body", V(1.1, 0.9, 2.0), CFrame.new(0, 1.15, 0), coat)
	piece("Head", V(0.95, 0.9, 0.95), CFrame.new(0, 1.75, -1.15), coat)
	piece("Snout", V(0.6, 0.4, 0.5), CFrame.new(0, 1.55, -1.75), rgb(240, 214, 170))
	piece("Nose", V(0.25, 0.2, 0.15), CFrame.new(0, 1.7, -2.02), C.Dark)
	for _, x in { -0.4, 0.4 } do
		piece("Ear", V(0.22, 0.6, 0.4), CFrame.new(x, 2.1, -1.05) * CFrame.Angles(0, 0, x * 0.6), dark)
		piece("Eye", V(0.15, 0.15, 0.05), CFrame.new(x * 0.55, 1.9, -1.64), C.Dark)
	end
	for _, x in { -0.35, 0.35 } do
		for _, z in { -0.7, 0.7 } do
			piece("Leg", V(0.3, 0.75, 0.3), CFrame.new(x, 0.38, z), coat)
		end
	end
	piece("Tail", V(0.2, 0.2, 0.8), CFrame.new(0, 1.55, 1.2) * CFrame.Angles(math.rad(35), 0, 0), dark)
	piece("Collar", V(1.0, 0.18, 0.4), CFrame.new(0, 1.35, -0.85), C.Red)
	m.Parent = a.model
	-- The leash: a Beam from Dev's right hand to the collar (no part needed).
	local hand = Instance.new("Attachment")
	hand.Name = "LeashHand"
	hand.Position = V(0, -1 * s, 0)
	hand.Parent = a.model:FindFirstChild("Right Arm")
	local collar = Instance.new("Attachment")
	collar.Name = "LeashCollar"
	collar.Parent = m:FindFirstChild("Collar")
	local leash = Instance.new("Beam")
	leash.Attachment0 = hand
	leash.Attachment1 = collar
	leash.Width0 = 0.08
	leash.Width1 = 0.08
	leash.Color = ColorSequence.new(C.Red)
	leash.CurveSize0 = 0.6
	leash.FaceCamera = true
	leash.Segments = 6
	leash.Parent = hand
end

-- A bunch of balloons held up by the seller (welded to his left arm).
local function addBalloonBunch(a: Agent)
	local arm = a.model:FindFirstChild("Left Arm") :: BasePart
	local torso = a.model:FindFirstChild("Torso") :: BasePart
	local s = a.scale
	local hand = Instance.new("Attachment")
	hand.Name = "Hand"
	hand.Position = V(0, -1 * s, 0)
	hand.Parent = arm
	-- The bunch floats above his left shoulder; welded to the torso so arm
	-- animations only tug the strings (Beams), not the balloons.
	local top = torso.CFrame * CFrame.new(-2.2 * s, 1.5 * s, 0)
	for i = 1, 6 do
		local ang = i * math.pi * 2 / 6
		local p = Instance.new("Part")
		p.Name = "Balloon"
		p.Shape = Enum.PartType.Ball
		p.Size = V(1.5, 1.5, 1.5)
		p.Color = BALLOON_COLORS[(i - 1) % #BALLOON_COLORS + 1]
		p.Reflectance = 0.08
		p.Material = Enum.Material.SmoothPlastic
		p.CFrame = CFrame.new(top.Position + V(math.cos(ang) * 1.1, 2.8 + (i % 2) * 0.8, math.sin(ang) * 1.1))
		p.Anchored = false
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.Massless = true
		p.CastShadow = false
		p.Parent = a.model
		local w = Instance.new("WeldConstraint")
		w.Part0 = torso
		w.Part1 = p
		w.Parent = p
		local att = Instance.new("Attachment")
		att.Position = V(0, -0.75, 0)
		att.Parent = p
		local string_ = Instance.new("Beam")
		string_.Attachment0 = att
		string_.Attachment1 = hand
		string_.Width0 = 0.05
		string_.Width1 = 0.05
		string_.FaceCamera = true
		string_.Color = ColorSequence.new(C.White)
		string_.Parent = att
	end
end

-- A part-built guitar for the street musician, plus an open case on the ground.
local function addGuitar(a: Agent, props: Instance)
	local torso = a.model:FindFirstChild("Torso") :: BasePart
	local s = a.scale
	local function piece(name: string, size: Vector3, at: CFrame, color: Color3)
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size * s
		p.CFrame = torso.CFrame * CFrame.new(at.Position * s) * at.Rotation
		p.Color = color
		p.Material = Enum.Material.SmoothPlastic
		p.Anchored = false
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.Massless = true
		p.Parent = a.model
		local w = Instance.new("WeldConstraint")
		w.Part0 = torso
		w.Part1 = p
		w.Parent = p
	end
	local tilt = CFrame.Angles(0, 0, math.rad(-55))
	piece("GuitarBody", V(1.5, 1.7, 0.4), CFrame.new(-0.3, -0.5, -0.75) * tilt, C.Wood)
	piece("GuitarHole", V(0.5, 0.5, 0.42), CFrame.new(-0.3, -0.5, -0.76) * tilt, C.Dark)
	piece("GuitarNeck", V(0.28, 2.4, 0.2), CFrame.new(0.95, 0.35, -0.8) * tilt, P.Brownish)
	piece("GuitarHead", V(0.4, 0.5, 0.22), CFrame.new(1.95, 1.05, -0.8) * tilt, C.Dark)
	-- Open case on the ground in front (anchored prop).
	local spot = a.root.CFrame * CFrame.new(0, -3 * s, -2.6 * s)
	local case = Instance.new("Part")
	case.Name = "GuitarCase"
	case.Size = V(1.6, 0.35, 3.2)
	case.CFrame = spot * CFrame.new(0, 0.18, 0) * CFrame.Angles(0, math.rad(80), 0)
	case.Color = C.Dark
	case.Anchored = true
	case.CanCollide = false
	case.CanTouch = false
	case.CanQuery = false
	case.Parent = props
	local lining = case:Clone()
	lining.Name = "CaseLining"
	lining.Size = V(1.3, 0.37, 2.9)
	lining.Color = C.Red
	lining.Material = Enum.Material.Fabric
	lining.Parent = props
end

local function addFlag(a: Agent, color: Color3)
	local arm = a.model:FindFirstChild("Right Arm") :: BasePart
	local s = a.scale
	local function piece(name: string, size: Vector3, at: Vector3, col: Color3)
		local p = Instance.new("Part")
		p.Name = name
		p.Size = size * s
		p.CFrame = arm.CFrame * CFrame.new(at * s)
		p.Color = col
		p.Material = Enum.Material.SmoothPlastic
		p.Anchored = false
		p.CanCollide = false
		p.CanTouch = false
		p.CanQuery = false
		p.Massless = true
		p.Parent = a.model
		local w = Instance.new("WeldConstraint")
		w.Part0 = arm
		w.Part1 = p
		w.Parent = p
	end
	piece("FlagPole", V(0.2, 5, 0.2), V(0, 1.2, -0.6), C.White)
	piece("FlagCloth", V(0.1, 1.5, 2.2), V(0, 2.9, 0.55), color)
	piece("FlagStar", V(0.12, 0.6, 0.6), V(0, 2.9, 0.55), C.Gold)
end

---------------------------------------------------------------------------
-- Walking
---------------------------------------------------------------------------

local function setPath(a: Agent, points: { PathPoint }, onArrive: ((Agent) -> ())?)
	a.path = points
	a.onArrive = onArrive
	a.state = "walk"
	a.moveT = 0
	a.best = math.huge
	a.stuckT = 0
	a.jumped = false
end

local decide: (Agent) -> ()
local goNext: (Agent) -> ()

local function unanchorAt(a: Agent, cf: CFrame)
	a.root.Anchored = true
	a.root.CFrame = cf
	a.root.Anchored = false
	setOwner(a)
end

local function sitDown(a: Agent, info: SeatInfo)
	info.taken = a
	a.seat = info
	a.root.Anchored = true
	a.root.CFrame = seatCF(info, a.scale)
	setPose(a, "sit")
	a.state = "sit"
	a.timer = rng:NextNumber(12, 30)
end

local function standUp(a: Agent)
	local info = a.seat
	if not info then
		return
	end
	info.taken = nil
	a.seat = nil
	setPose(a, "")
	local face = info.approach + flat(info.seat.CFrame.LookVector) * 3
	unanchorAt(a, standingCF(info.approach, face, a.scale) + V(0, 0.2, 0))
end

local function pickSeat(node: string, playerPos: { Vector3 }): SeatInfo?
	local options = {}
	for _, info in seats do
		if
			info.node == node
			and not info.reserved
			and not info.taken
			and info.seat.Occupant == nil
			and nearestPlayerDist(info.seat.Position, playerPos) > 10
		then
			table.insert(options, info)
		end
	end
	if #options == 0 then
		return nil
	end
	return options[rng:NextInteger(1, #options)]
end

local function pickQueue(node: string): Queue?
	local options = {}
	for _, q in queues do
		if q.node == node and #q.members < #q.slots then
			table.insert(options, q)
		end
	end
	if #options == 0 then
		return nil
	end
	return options[rng:NextInteger(1, #options)]
end

local function leaveQueue(a: Agent)
	local q = a.queue
	if not q then
		return
	end
	local idx = table.find(q.members, a)
	if idx then
		table.remove(q.members, idx)
	end
	a.queue = nil
	a.serveT = nil
	local node = q.node
	local first = q.slots[1]
	local away = flat(first - q.shop)
	local side = if away.Magnitude > 0.1 then V(-away.Z, 0, away.X).Unit * 3 else V(3, 0, 0)
	local pts: { PathPoint } = { { pos = first + side } }
	if node then
		table.insert(pts, { pos = NODES[node] })
	end
	setPath(a, pts, goNext)
end

local playerPositions: { Vector3 } = {}

decide = function(a: Agent)
	local node = a.node
	if not node then
		return
	end
	if (a.def.likesSit or 0) > 0 and rng:NextNumber() < (a.def.likesSit or 0) then
		local info = pickSeat(node, playerPositions)
		if info then
			info.taken = a -- reserve while walking over
			local chosen = info
			setPath(a, { { pos = info.approach } }, function(ag)
				if chosen.seat.Occupant == nil and nearestPlayerDist(chosen.seat.Position, playerPositions) > 8 then
					sitDown(ag, chosen)
				else
					chosen.taken = nil
					setPath(ag, { { pos = NODES[node] } }, goNext)
				end
			end)
			return
		end
	end
	if (a.def.likesShop or 0) > 0 and rng:NextNumber() < (a.def.likesShop or 0) then
		local q = pickQueue(node)
		if q then
			table.insert(q.members, a)
			a.queue = q
			a.state = "queue"
			a.moveT = 0
			a.best = math.huge
			a.stuckT = 0
			return
		end
	end
	if not nodeInSight[node] and rng:NextNumber() < 0.25 then
		a.state = "wait"
		a.timer = rng:NextNumber(2, 5)
		a.humanoid:MoveTo(a.root.Position)
		if rng:NextNumber() < 0.35 then
			gesture(a, if rng:NextNumber() < 0.5 then "wave" else "point")
		end
		return
	end
	goNext(a)
end

goNext = function(a: Agent)
	local node = a.node
	if not node then
		return
	end
	local options = {}
	for _, n in adjacency[node] or {} do
		if (not a.region or a.region[n]) and n ~= a.prev then
			table.insert(options, n)
		end
	end
	if #options == 0 then
		for _, n in adjacency[node] or {} do
			if not a.region or a.region[n] then
				table.insert(options, n)
			end
		end
	end
	if #options == 0 then
		a.state = "wait"
		a.timer = 5
		return
	end
	local nxt = options[rng:NextInteger(1, #options)]
	a.nextNode = nxt
	local jitter = V(rng:NextNumber(-1, 1), 0, rng:NextNumber(-1, 1))
	local pts: { PathPoint } = {}
	if CROSS_EDGE[node] == nxt then
		-- Over the zebra bars: curb -> bars -> other curb.
		local fromZ, toZ = NODES[node].Z, NODES[nxt].Z
		local dir = if toZ > fromZ then 1 else -1
		local x = R.crosswalkWidth / 2 - 0.5
		table.insert(pts, { pos = V(x, 0, R.z - dir * (R.width / 2 + 0.6)), cross = true })
		table.insert(pts, { pos = V(x, 0, R.z + dir * (R.width / 2 + 0.6)) })
		jitter = Vector3.zero
	end
	table.insert(pts, { pos = NODES[nxt] + jitter })
	setPath(a, pts, function(ag)
		ag.prev = ag.node
		ag.node = ag.nextNode
		decide(ag)
	end)
end

local ARRIVE = 1.3

local function stepWalk(a: Agent, dt: number)
	local point = a.path[1]
	if not point then
		a.state = "idle"
		local cb = a.onArrive
		a.onArrive = nil
		if cb then
			cb(a)
		end
		return
	end
	local pos = a.root.Position
	-- Wait at the curb until the crosswalk is clear (cars stop for us meanwhile).
	if point.cross and not a.crossOK then
		if crosswalkClear() then
			a.crossOK = true
			a.moveT = 0
		else
			if a.moveT ~= -1 then
				a.humanoid:MoveTo(pos)
				a.moveT = -1
			end
			return
		end
	end
	local d = flatDist(pos, point.pos)
	if d < ARRIVE * a.scale + 0.3 then
		table.remove(a.path, 1)
		a.crossOK = false
		a.moveT = 0
		a.best = math.huge
		a.stuckT = 0
		a.jumped = false
		if #a.path == 0 then
			a.state = "idle"
			local cb = a.onArrive
			a.onArrive = nil
			if cb then
				cb(a)
			end
		end
		return
	end
	a.moveT -= dt
	if a.moveT <= 0 then
		a.humanoid:MoveTo(V(point.pos.X, pos.Y - 3 * a.scale, point.pos.Z))
		a.moveT = 2.5
	end
	if d < a.best - 0.25 then
		a.best = d
		a.stuckT = 0
	else
		a.stuckT += dt
	end
	if a.stuckT > 2.5 and not a.jumped then
		a.humanoid.Jump = true
		a.jumped = true
	end
	if a.stuckT > 5 then
		-- Still stuck: hop to the waypoint (rare; keeps the town moving).
		unanchorAt(a, standingCF(point.pos, point.pos + (point.pos - pos), a.scale) + V(0, 0.3, 0))
		a.stuckT = 0
		a.best = math.huge
		a.moveT = 0
	end
end

local function stepQueue(a: Agent, dt: number)
	local q = a.queue
	if not q then
		goNext(a)
		return
	end
	local idx = table.find(q.members, a) or #q.slots
	local slot = q.slots[math.min(idx, #q.slots)]
	local pos = a.root.Position
	local d = flatDist(pos, slot)
	if d > 1.1 then
		a.moveT -= dt
		if a.moveT <= 0 then
			a.humanoid:MoveTo(V(slot.X, pos.Y - 3 * a.scale, slot.Z))
			a.moveT = 2.5
		end
		if d < a.best - 0.25 then
			a.best = d
			a.stuckT = 0
		else
			a.stuckT += dt
		end
		if a.stuckT > 6 then
			unanchorAt(a, standingCF(slot, q.shop, a.scale) + V(0, 0.3, 0))
			a.stuckT = 0
			a.best = math.huge
		end
		return
	end
	a.best = math.huge
	a.stuckT = 0
	if a.moveT ~= -1 then
		a.humanoid:MoveTo(pos)
		a.moveT = -1
	end
	if idx == 1 then
		if not a.serveT then
			a.serveT = rng:NextNumber(4, 7)
			gesture(a, "point")
		end
		a.serveT -= dt
		if a.serveT <= 0 then
			gesture(a, "wave")
			leaveQueue(a)
		end
	end
end

---------------------------------------------------------------------------
-- Role set-up
---------------------------------------------------------------------------

local function nearestSeat(pos: Vector3, parentName: string?): SeatInfo?
	local best, bestD = nil, 20
	for _, info in seats do
		if parentName and (info.seat.Parent and info.seat.Parent.Name) ~= parentName then
			continue
		end
		local d = flatDist(info.seat.Position, pos)
		if d < bestD then
			best, bestD = info, d
		end
	end
	return best
end

local MAIL_XS = { -105, -75, -45, -15, 15, 45, 75, 105 }
local SIDEWALK_S = R.z + R.width / 2 + R.sidewalk / 2
local SIDEWALK_N = R.z - R.width / 2 - R.sidewalk / 2
local DOG_Z = SIDEWALK_N - 1 -- the dog trots on the plaza side, never on the road

type Plan = {
	cf: CFrame,
	seat: SeatInfo?,
	route: { PathPoint }?,
}

-- Works out where (and how) a townsperson starts. Rigs are built straight at
-- this CFrame: moving a root outside Workspace would not drag its joints along.
local function planRole(def: PersonDef): Plan?
	local role = def.role
	local scale = SCALE[def.age] or 1
	if role == "wander" then
		local p = NODES[def.start or "R0"]
		return { cf = standingCF(p, p + V(1, 0, 0), scale) + V(0, 0.2, 0) }
	elseif role == "mail" then
		local route: { PathPoint } = {}
		for _, x in MAIL_XS do
			table.insert(route, { pos = V(x + 2.6, 0, SIDEWALK_S) })
			table.insert(route, { pos = V(x, 0, SIDEWALK_S + 4.5) })
			table.insert(route, { pos = V(x - 2.6, 0, SIDEWALK_S) })
		end
		local p = route[1].pos
		return { cf = standingCF(p, p + V(1, 0, 0), scale) + V(0, 0.2, 0), route = route }
	elseif role == "dog" then
		local p = V(-60, 0, DOG_Z)
		return { cf = standingCF(p, p + V(1, 0, 0), scale) + V(0, 0.2, 0) }
	elseif role == "swing" or role == "benchsit" then
		local info: SeatInfo? = nil
		if role == "swing" then
			-- Decor's swing set; take the seat with the larger Z.
			for _, s in seats do
				if s.seat.Parent and s.seat.Parent.Name == "SwingSet" and not s.taken then
					if not info or s.seat.Position.Z > info.seat.Position.Z then
						info = s
					end
				end
			end
		else
			info = nearestSeat(V(-94, 0, 14), "Bench")
		end
		if not info or info.taken or inSightline(info.seat.Position, 1) then
			return nil
		end
		info.reserved = true
		return { cf = seatCF(info, scale), seat = info }
	end
	if not def.pos then
		return nil
	end
	return { cf = standingCF(def.pos, def.face, scale) }
end

local function setupRole(a: Agent, plan: Plan)
	local def = a.def
	local role = def.role
	if role == "wander" then
		a.node = def.start or "R0"
		a.region = REGIONS[def.region or "plaza"]
		a.root.Anchored = false
		a.state = "wait"
		a.timer = rng:NextNumber(0.5, 3)
	elseif role == "mail" then
		a.route = plan.route
		a.routeI = 1
		a.routeDir = 1
		a.root.Anchored = false
		a.state = "wait"
		a.timer = 1
	elseif role == "dog" then
		addDog(a)
		a.root.Anchored = false
		a.routeDir = 1
		a.state = "wait"
		a.timer = 1
	elseif role == "swing" or role == "benchsit" then
		local info = plan.seat :: SeatInfo
		info.taken = a
		a.seat = info
		a.home = plan.cf
		local front = flat(info.seat.CFrame.LookVector).Unit
		local right = V(-front.Z, 0, front.X)
		local stand = flat(info.seat.Position) + front * 2.5 + right * 3.5
		a.standCF = standingCF(stand, flat(info.seat.Position) + front * 6, a.scale)
		if role == "swing" then
			local seat = info.seat
			a.model:SetAttribute("SwingPivot", seat.Position + V(0, 8 - 1.8, 0)) -- top bar 8 up, seat 1.8 up
			local link = Instance.new("ObjectValue")
			link.Name = "SwingSeat"
			link.Value = seat
			link.Parent = a.model
			setPose(a, "swing")
		else
			setPose(a, "sit")
		end
		a.state = "seated"
	else
		a.home = plan.cf
		a.state = "static"
		if role == "seller" then
			addBalloonBunch(a)
		elseif role == "dance" then
			setPose(a, "dance")
		elseif role == "musician" then
			setPose(a, "play")
		elseif role == "ball" then
			setPose(a, "ball")
			a.model:SetAttribute("BallSide", def.group)
		end
	end
end

-- Mail carrier: front path to front path along the south sidewalk, and back.
local function stepMail(a: Agent)
	local route = a.route
	if not route then
		return
	end
	local point = route[a.routeI]
	local isDoor = point.pos.Z > SIDEWALK_S + 2
	setPath(a, { { pos = point.pos } }, function(ag)
		if isDoor then
			gesture(ag, "point")
			ag.state = "wait"
			ag.timer = rng:NextNumber(1.5, 2.5)
		else
			ag.state = "wait"
			ag.timer = 0
		end
		local nextI = ag.routeI + ag.routeDir
		if nextI < 1 or nextI > #route then
			ag.routeDir = -ag.routeDir
			nextI = ag.routeI + ag.routeDir
		end
		ag.routeI = nextI
	end)
end

-- Dog walker: strolls the north sidewalk, stopping now and then to let the dog sniff.
local function stepDog(a: Agent)
	local x = a.root.Position.X
	local goal = x + a.routeDir * rng:NextNumber(18, 40)
	if goal > 110 or goal < -110 then
		a.routeDir = -a.routeDir
		goal = math.clamp(goal, -110, 110)
	end
	if math.abs(goal) < 10 then
		goal = a.routeDir * 12 -- never pause by the crosswalk (camera line + traffic)
	end
	setPath(a, { { pos = V(goal, 0, DOG_Z) } }, function(ag)
		ag.state = "wait"
		ag.timer = rng:NextNumber(2, 5)
		if rng:NextNumber() < 0.3 then
			gesture(ag, "laugh")
		end
	end)
end

-- Seated statics (swing kid, bench grandpa) make room when a player comes close.
local function stepSeated(a: Agent, dt: number)
	local info = a.seat
	if not info then
		return
	end
	local near = nearestPlayerDist(info.seat.Position, playerPositions)
	if a.state == "seated" then
		if near < 7 or info.seat.Occupant ~= nil then
			setPose(a, "")
			a.state = "aside"
			a.clearT = 0
			local cf = a.standCF
			if cf then
				-- Let the client stop the swing first, then step aside.
				task.delay(0.25, function()
					if a.state == "aside" then
						a.root.CFrame = cf
					end
				end)
			end
			gesture(a, "wave")
		end
	elseif a.state == "aside" then
		if near > 11 and info.seat.Occupant == nil then
			a.clearT += dt
		else
			a.clearT = 0
		end
		if a.clearT > 6 then
			a.root.CFrame = a.home :: CFrame
			a.state = "seated"
			-- Pose after the move has replicated, so the client swings from the seat.
			task.delay(0.25, function()
				if a.state == "seated" then
					setPose(a, if a.role == "swing" then "swing" else "sit")
				end
			end)
		end
	end
end

local GESTURES = {
	group = { "wave", "point", "laugh", "point", "wave" },
	cheer = { "cheer", "cheer", "wave" },
	seller = { "wave", "point" },
	musician = { "laugh" },
	ball = {},
	dance = {},
	swing = {},
	benchsit = { "wave" },
}

local function stepStatic(a: Agent, dt: number)
	local list = GESTURES[a.role]
	if not list or #list == 0 then
		return
	end
	a.gestureT -= dt
	if a.gestureT <= 0 then
		gesture(a, list[rng:NextInteger(1, #list)])
		a.gestureT = if a.role == "group" then rng:NextNumber(2.5, 6) else rng:NextNumber(5, 11)
	end
end

local function stepAgent(a: Agent, dt: number)
	local role = a.role
	if role == "swing" or role == "benchsit" then
		stepSeated(a, dt)
		stepStatic(a, dt)
		return
	end
	if a.state == "static" then
		stepStatic(a, dt)
		return
	end
	if a.state == "walk" then
		stepWalk(a, dt)
	elseif a.state == "queue" then
		stepQueue(a, dt)
	elseif a.state == "sit" then
		a.timer -= dt
		local info = a.seat
		local near = if info then nearestPlayerDist(info.seat.Position, playerPositions) else 99
		if a.timer <= 0 or near < 6 or (info and info.seat.Occupant ~= nil) then
			standUp(a)
			if a.node then
				setPath(a, { { pos = NODES[a.node] } }, goNext)
			else
				a.state = "wait"
				a.timer = 1
			end
		elseif rng:NextNumber() < dt * 0.05 then
			gesture(a, "laugh")
		end
	elseif a.state == "wait" or a.state == "idle" then
		a.timer -= dt
		if a.timer <= 0 then
			if role == "mail" then
				stepMail(a)
			elseif role == "dog" then
				stepDog(a)
			elseif a.node then
				goNext(a)
			end
		end
	end
end

---------------------------------------------------------------------------
-- Events (one at a time, every few minutes)
---------------------------------------------------------------------------

local eventRunning = false
local eventN = 0
local nextEventAt = 0
local paradeAgents: { Agent } = {}
local eventOrder: { string } = {}

local PARADE_ROUTE: { Vector3 } = {}
do
	table.insert(PARADE_ROUTE, V(40, 0, -1))
	for i = 0, 8 do
		local ang = math.rad(i * 45)
		table.insert(PARADE_ROUTE, V(16 * math.cos(ang), 0, 16 * math.sin(ang)))
	end
	table.insert(PARADE_ROUTE, V(40, 0, -1))
	table.insert(PARADE_ROUTE, V(76, 0, -1))
end

local function everyoneCheers()
	for _, a in agents do
		if a.role ~= "mail" and rng:NextNumber() < 0.85 then
			task.delay(rng:NextNumber(0, 0.6), function()
				gesture(a, "cheer")
			end)
		end
	end
end

local function clearParade()
	for _, a in paradeAgents do
		if a.model.Parent then
			a.model:Destroy()
		end
	end
	table.clear(paradeAgents)
end

local function startEvent(root: Model, kind: string)
	eventRunning = true
	eventN += 1
	local nowRel = workspace:GetServerTimeNow() - t0
	root:SetAttribute("Event", kind)
	root:SetAttribute("EventT", nowRel)
	root:SetAttribute("EventN", eventN)
	local myN = eventN
	local duration = 14
	if kind == "fireworks" or kind == "balloons" then
		everyoneCheers()
		task.delay(5, everyoneCheers)
	elseif kind == "parade" then
		duration = 45
		local folder = root:FindFirstChild("Parade") :: Folder
		local colors = { C.Red, C.Gold, C.Royal, P.Lime, P.Pink }
		local looks = {
			{ "kid", P.Peach, C.Red, C.White, { "short", P.HBrown } },
			{ "adult", P.Brown, C.Royal, C.White, { "curly", P.HDark } },
			{ "kid", P.Tan, C.Gold, P.Navy, { "pigtails", P.HDark } },
			{ "adult", P.Pale, P.Lime, P.Navy, { "pony", P.HRed } },
			{ "kid", P.Warm, P.Pink, C.White, { "spiky", P.HBlond } },
		}
		for i, look in looks do
			local def: PersonDef = {
				name = "Marcher" .. i,
				age = look[1],
				skin = look[2],
				shirt = look[3],
				pants = look[4],
				shoes = C.Dark,
				hair = look[5],
				dress = function(r)
					-- A tall band hat with a gold plume.
					add(r, "Head", "BandHat", V(1.3, 1.0, 1.3), CFrame.new(0, 0.95, 0), C.Royal)
					add(r, "Head", "HatBand", V(1.34, 0.2, 1.34), CFrame.new(0, 0.6, 0), C.Gold)
					add(r, "Head", "Plume", V(0.3, 0.7, 0.3), CFrame.new(0, 1.7, 0), C.Gold)
				end,
				role = "parade",
			}
			local startPos = V(76 + i * 3.2, 0, -1)
			local scale = SCALE[look[1]]
			local cf = standingCF(startPos, startPos - V(1, 0, 0), scale)
			local a = buildPerson(def, cf, folder)
			addFlag(a, colors[i])
			makeGhostly(a.model)
			a.humanoid.WalkSpeed = 7
			a.root.Anchored = false
			setOwner(a)
			local pts: { PathPoint } = {}
			for _, p in PARADE_ROUTE do
				table.insert(pts, { pos = p })
			end
			table.insert(pts, { pos = V(76 + i * 3.2, 0, -1) })
			setPath(a, pts, function(ag)
				ag.state = "done"
			end)
			table.insert(paradeAgents, a)
		end
		task.delay(1.5, everyoneCheers)
	end
	task.delay(duration, function()
		if eventN ~= myN then
			return
		end
		if kind == "parade" then
			clearParade()
		end
		root:SetAttribute("Event", "")
		eventRunning = false
		nextEventAt = os.clock() + rng:NextNumber(150, 240)
	end)
end

local function stepEvents(root: Model, dt: number)
	for _, a in paradeAgents do
		if a.state == "walk" then
			stepWalk(a, dt)
		end
	end
	if eventRunning or os.clock() < nextEventAt then
		return
	end
	if #eventOrder == 0 then
		-- With the city's day/night cycle on, fireworks are its night show only.
		if workspace:GetAttribute("CityDayNight") == true then
			eventOrder = { "parade", "balloons" }
		else
			eventOrder = { "fireworks", "parade", "balloons" }
		end
		for i = #eventOrder, 2, -1 do
			local j = rng:NextInteger(1, i)
			eventOrder[i], eventOrder[j] = eventOrder[j], eventOrder[i]
		end
	end
	startEvent(root, table.remove(eventOrder, 1) :: string)
end

-- Starts one event now (used by the city's night fireworks show). Returns
-- false if Life isn't running, is paused for filming, or an event is on.
function Life.triggerEvent(kind: string): boolean
	local root = lifeRoot
	if not root or paused or eventRunning or root.Parent ~= workspace then
		return false
	end
	if kind ~= "fireworks" and kind ~= "parade" and kind ~= "balloons" then
		return false
	end
	startEvent(root, kind)
	return true
end

local function cancelEvent(root: Model)
	if eventRunning then
		eventN += 1
		clearParade()
		root:SetAttribute("Event", "")
		eventRunning = false
	end
	nextEventAt = os.clock() + 60
end

---------------------------------------------------------------------------
-- Props and audio
---------------------------------------------------------------------------

local function buildBall(props: Instance)
	local a, b = SPOT.BallA, SPOT.BallB
	local ball = Instance.new("Part")
	ball.Name = "PlayBall"
	ball.Shape = Enum.PartType.Ball
	ball.Size = V(1.1, 1.1, 1.1)
	ball.Color = C.Red
	ball.Material = Enum.Material.SmoothPlastic
	ball.Anchored = true
	ball.CanCollide = false
	ball.CanTouch = false
	ball.CanQuery = false
	local ha = V(a.X, groundY(a.X, a.Z) + 2.4, a.Z)
	local hb = V(b.X, groundY(b.X, b.Z) + 2.4, b.Z)
	ball.CFrame = CFrame.new(ha)
	ball:SetAttribute("A", ha)
	ball:SetAttribute("B", hb)
	ball:SetAttribute("Period", 1.6)
	local band = Instance.new("Part")
	band.Name = "BallBand"
	band.Size = V(1.14, 0.25, 1.14)
	band.Shape = Enum.PartType.Cylinder
	band.Color = C.White
	band.Anchored = true
	band.CanCollide = false
	band.CanTouch = false
	band.CanQuery = false
	band.CFrame = ball.CFrame
	band.Parent = ball
	ball.Parent = props
end

local function soundAt(
	parent: Instance,
	name: string,
	pos: Vector3,
	id: number?,
	volume: number,
	minD: number,
	maxD: number
)
	if not id then
		return -- TODO id: skipped safely
	end
	local p = Instance.new("Part")
	p.Name = name
	p.Size = V(1, 1, 1)
	p.CFrame = CFrame.new(pos)
	p.Transparency = 1
	p.Anchored = true
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.CastShadow = false
	local snd = Instance.new("Sound")
	snd.Name = name
	snd.SoundId = "rbxassetid://" .. tostring(id)
	snd.Looped = true
	snd.Volume = volume
	snd.RollOffMode = Enum.RollOffMode.InverseTapered
	snd.RollOffMinDistance = minD
	snd.RollOffMaxDistance = maxD
	snd.Playing = true
	snd.Parent = p
	p.Parent = parent
end

local function buildAudio(root: Model)
	local folder = newFolder(root, "Audio")
	local A = Life.AUDIO
	soundAt(folder, "Fountain", V(0, 4, 0), A.fountain, 0.35, 8, 55)
	local stage = Layout.DanceStage.center
	soundAt(folder, "PlazaMusic", V(stage.X, 7, stage.Z), A.music, 0.3, 22, 120)
	soundAt(folder, "Crowd", V(0, 6, -20), A.crowd, 0.2, 30, 110)
	-- The client plays one-shots (birds, pops, fanfare); give it the ids.
	for key, id in A do
		if type(id) == "number" then
			root:SetAttribute("Audio_" .. key, id)
		elseif type(id) == "table" then
			local parts = {}
			for _, n in id do
				table.insert(parts, tostring(n))
			end
			root:SetAttribute("Audio_" .. key, table.concat(parts, ","))
		end
	end
end

---------------------------------------------------------------------------
-- Film-safe pause
---------------------------------------------------------------------------

local function applyFilm(root: Model)
	local film = workspace:GetAttribute("FilmScene") == true
	if film == paused then
		return
	end
	paused = film
	if film then
		cancelEvent(root)
		root.Parent = ServerStorage
	else
		root.Parent = workspace
		for _, a in agents do
			setOwner(a)
			a.moveT = 0
			a.best = math.huge
			a.stuckT = 0
		end
		for _, v in vehicles do
			v.sentT = -math.huge -- republish state
		end
	end
end

---------------------------------------------------------------------------
-- Entry point
---------------------------------------------------------------------------

function Life.init(): Model?
	if workspace:FindFirstChild(ROOT_NAME) or ServerStorage:FindFirstChild(ROOT_NAME) then
		return (workspace:FindFirstChild(ROOT_NAME) or ServerStorage:FindFirstChild(ROOT_NAME)) :: Model
	end
	setupCollisionGroups()
	watchPlayers()

	local root = Instance.new("Model")
	root.Name = ROOT_NAME
	lifeRoot = root
	t0 = workspace:GetServerTimeNow()
	root:SetAttribute("T0", t0)
	local people = newFolder(root, "People")
	newFolder(root, "Parade")
	local props = newFolder(root, "Props")

	buildGraph()
	findSeats()
	findQueues()
	attachActivities()

	-- Townspeople. Built while the root is still parented to nil, so the raycasts
	-- (groundY, clearLine) never see them; the root is parented at the end.
	for _, def in PEOPLE do
		local ok, err = pcall(function()
			if def.pos and inSightline(def.pos, 1) then
				warn(string.format("[Life] %s's spot is in a camera sightline; skipped", def.name))
				return
			end
			local plan = planRole(def)
			if not plan then
				warn(string.format("[Life] no free spot or seat for %s; skipped", def.name))
				return
			end
			local a = buildPerson(def, plan.cf, people)
			setupRole(a, plan)
			if def.role == "musician" then
				addGuitar(a, props)
			end
			makeGhostly(a.model)
			table.insert(agents, a)
		end)
		if not ok then
			warn(string.format("[Life] could not build %s: %s", def.name, tostring(err)))
		end
	end

	buildBall(props)
	buildTraffic(root)
	buildAudio(root)

	-- Count the parts Life adds (budget: ~900).
	local count = 0
	for _, d in root:GetDescendants() do
		if d:IsA("BasePart") then
			count += 1
		end
	end
	root:SetAttribute("PartCount", count)

	root.Parent = workspace
	for _, a in agents do
		setOwner(a)
	end

	nextEventAt = os.clock() + rng:NextNumber(60, 90)
	workspace:GetAttributeChangedSignal("FilmScene"):Connect(function()
		applyFilm(root)
	end)
	applyFilm(root)

	-- Main loop: AI + traffic at 10 Hz.
	task.spawn(function()
		local last = os.clock()
		while true do
			task.wait(TICK)
			local now = os.clock()
			local dt = math.min(now - last, 0.5)
			last = now
			if paused then
				continue
			end
			table.clear(playerPositions)
			local busy = false
			for _, plr in Players:GetPlayers() do
				local ch = plr.Character
				local hrp = ch and ch:FindFirstChild("HumanoidRootPart") :: BasePart?
				if hrp then
					table.insert(playerPositions, hrp.Position)
					if inCrossZone(hrp.Position) then
						busy = true
					end
				end
			end
			for _, a in agents do
				if not busy and not a.root.Anchored and inCrossZone(a.root.Position) then
					busy = true
				end
			end
			for _, a in agents do
				local ok, err = pcall(stepAgent, a, dt)
				if not ok then
					warn("[Life] " .. a.def.name .. ": " .. tostring(err))
					a.state = "wait"
					a.timer = 3
				end
			end
			local ok, err = pcall(function()
				updateTraffic(dt, busy, playerPositions, workspace:GetServerTimeNow() - t0)
				stepEvents(root, dt)
			end)
			if not ok then
				warn("[Life] " .. tostring(err))
			end
		end
	end)

	print(
		string.format(
			"[Life] Brightville is alive: %d townspeople, %d vehicles, %d seats, %d queues, %d parts.",
			#agents,
			#vehicles,
			#seats,
			#queues,
			count
		)
	)
	return root
end

return Life
