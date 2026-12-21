--[[
	PlayPark
	--------
	A trampoline corner on the open grass west of the plaza (behind the swing
	set, south of the Ferris wheel): a soft floor, four trampolines, one big
	"super" trampoline, a cloud you can only reach by bouncing (with Cheer
	Stars on it, see QuestSpots), a low fence, an entrance arch, two benches
	and two lamps (Decor's own builders, so the lamps light up at night).

	Bouncing is done by the client (src/client/City.client.luau): any part
	tagged "Trampoline" pushes the local character up with the part's
	"Bounce" attribute (studs per second). No rewards here, it's just fun.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.CityParts)

local C = Layout.Colors
local part, trim, standing = CityParts.part, CityParts.trim, CityParts.standing

local PlayPark = {}

-- Footprint on the grass: { minX, maxX, minZ, maxZ }.
PlayPark.BOUNDS = { -150, -114, 10, 56 }
PlayPark.FLOOR_TOP = 0.2
-- The bounce-only cloud (its top surface centre). QuestSpots puts stars on it.
PlayPark.CLOUD = Vector3.new(-127, 12.5, 49)

local FLOOR_COLOR = Color3.fromRGB(150, 210, 240)
local PAD_COLORS = {
	Color3.fromRGB(255, 120, 110),
	Color3.fromRGB(255, 200, 70),
	Color3.fromRGB(120, 210, 120),
	Color3.fromRGB(170, 130, 240),
}

local function trampoline(parent: Instance, x: number, z: number, diameter: number, color: Color3, bounce: number)
	local m = CityParts.model(parent, "Trampoline")
	local top = PlayPark.FLOOR_TOP + 1.4
	local frame = CityParts.disc(m, "Frame", diameter, 1.4, x, top, z, color)
	local mat = CityParts.disc(m, "Mat", diameter - 1.4, 0.1, x, top + 0.05, z, Color3.fromRGB(40, 42, 54), {
		material = Enum.Material.Fabric,
		castShadow = false,
	})
	for _, p in { frame, mat } do
		p:SetAttribute("Bounce", bounce)
		CollectionService:AddTag(p, "Trampoline")
	end
	return m
end

local function fence(parent: Instance)
	local b = PlayPark.BOUNDS
	local minX, maxX, minZ, maxZ = b[1], b[2], b[3], b[4]
	local h = 1.6
	local color = C.White
	local function rail(x0: number, z0: number, x1: number, z1: number)
		local len = math.max(math.abs(x1 - x0), math.abs(z1 - z0))
		local size = if x0 == x1 then Vector3.new(0.5, h, len) else Vector3.new(len, h, 0.5)
		part(parent, "FenceRail", size, CFrame.new((x0 + x1) / 2, PlayPark.FLOOR_TOP + h / 2, (z0 + z1) / 2), color)
		local cap = Vector3.new(size.X + 0.2, 0.25, size.Z + 0.2)
		part(
			parent,
			"FenceCap",
			cap,
			CFrame.new((x0 + x1) / 2, PlayPark.FLOOR_TOP + h + 0.12, (z0 + z1) / 2),
			C.Gold,
			trim()
		)
	end
	rail(minX, minZ, maxX, minZ)
	rail(minX, maxZ, maxX, maxZ)
	rail(minX, minZ + 0.25, minX, maxZ - 0.25)
	-- East side (towards the plaza) has the entrance gap in the middle.
	local midZ = (minZ + maxZ) / 2
	rail(maxX, minZ + 0.25, maxX, midZ - 5)
	rail(maxX, midZ + 5, maxX, maxZ - 0.25)
end

local function entrance(parent: Instance)
	local b = PlayPark.BOUNDS
	local x = b[2]
	local midZ = (b[3] + b[4]) / 2
	for _, dz in { -5.6, 5.6 } do
		standing(parent, "GatePost", Vector3.new(1.2, 9, 1.2), x, PlayPark.FLOOR_TOP, midZ + dz, C.Red)
	end
	local board = part(
		parent,
		"GateSign",
		Vector3.new(0.5, 2.6, 12.6),
		CFrame.new(x, PlayPark.FLOOR_TOP + 9.6, midZ),
		C.Gold,
		{ castShadow = false }
	)
	CityParts.sign(board, Enum.NormalId.Right, "PLAY PARK", C.Red) -- +X, towards the plaza
	CityParts.sign(board, Enum.NormalId.Left, "PLAY PARK", C.Red)
end

local function cloud(parent: Instance)
	local c = PlayPark.CLOUD
	local m = CityParts.model(parent, "BounceCloud")
	part(m, "CloudTop", Vector3.new(9, 1, 9), CFrame.new(c.X, c.Y - 0.5, c.Z), C.White)
	for _, off in { Vector3.new(-3.4, -0.6, 2.6), Vector3.new(3.2, -0.5, -2.8), Vector3.new(0.4, -1.1, 0.2) } do
		part(m, "CloudPuff", Vector3.new(5.5, 5.5, 5.5), CFrame.new(c + off + Vector3.new(0, -1.2, 0)), C.White, {
			shape = Enum.PartType.Ball,
			canCollide = false,
		})
	end
end

function PlayPark.build(parent: Instance, decorBuilders: { [string]: any }?): Model
	local m = CityParts.model(parent, "PlayPark")
	local b = PlayPark.BOUNDS
	local minX, maxX, minZ, maxZ = b[1], b[2], b[3], b[4]
	local cx, cz = (minX + maxX) / 2, (minZ + maxZ) / 2

	-- Soft floor (a touch above the lawn patches so nothing flickers).
	part(
		m,
		"ParkFloor",
		Vector3.new(maxX - minX, PlayPark.FLOOR_TOP, maxZ - minZ),
		CFrame.new(cx, PlayPark.FLOOR_TOP / 2, cz),
		FLOOR_COLOR,
		{ material = Enum.Material.Fabric, castShadow = false }
	)
	-- Four trampolines and the super one under the cloud.
	trampoline(m, minX + 9, minZ + 9, 9, PAD_COLORS[1], 70)
	trampoline(m, maxX - 10, minZ + 9, 9, PAD_COLORS[2], 70)
	trampoline(m, minX + 9, cz + 1, 9, PAD_COLORS[3], 70)
	trampoline(m, maxX - 10, cz - 1, 9, PAD_COLORS[4], 70)
	trampoline(m, minX + 11, maxZ - 9, 12, C.Royal, 82)
	cloud(m)
	fence(m)
	entrance(m)

	-- Benches and lamps from Decor (lamps join Decor's night switch).
	if decorBuilders then
		local rng = Random.new(31)
		local y = PlayPark.FLOOR_TOP
		local function put(kind: string, at: Vector3, faceTo: Vector3)
			local builder = decorBuilders[kind]
			if not builder then
				return
			end
			local ok, err = pcall(
				builder,
				m,
				CFrame.lookAt(Vector3.new(at.X, y, at.Z), Vector3.new(faceTo.X, y, faceTo.Z)),
				rng,
				{ kind = kind }
			)
			if not ok then
				warn("[City] PlayPark " .. kind .. " failed: " .. tostring(err))
			end
		end
		put("bench", Vector3.new(maxX - 2.5, 0, minZ + 15), Vector3.new(cx, 0, minZ + 15))
		put("bench", Vector3.new(cx, 0, minZ + 2.5), Vector3.new(cx, 0, cz))
		put("lamp", Vector3.new(maxX - 2.5, 0, minZ + 2.5), Vector3.new(cx, 0, cz))
		put("lamp", Vector3.new(minX + 2.5, 0, maxZ - 22), Vector3.new(cx, 0, cz))
	end
	return m
end

return PlayPark
