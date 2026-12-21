--[[
	Signals
	-------
	Traffic lights, zebra crossings and street-name blades for Main Street.

	A traffic light is a thin pole with a dark housing on top. Its three lamps
	are short Neon cylinders that poke out of both sides of the housing, so
	traffic from the east and from the west sees the same light. The housing
	Model ("Head") is tagged "BrightvilleSignal" and carries a "Phase"
	attribute (seconds); StreetLife.client.luau cycles the lamp colours on
	every client from the shared server clock. Only colours change.

	Built from plain parts. No asset ids, no brands.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Layout = require(ReplicatedStorage.Shared.Layout)

local C = Layout.Colors

local Signals = {}

Signals.TAG = "BrightvilleSignal"

-- Keep in step with src/client/StreetLife.client.luau.
Signals.ON = {
	Red = Color3.fromRGB(255, 64, 52),
	Amber = Color3.fromRGB(255, 184, 40),
	Green = Color3.fromRGB(70, 235, 110),
}
Signals.OFF = {
	Red = Color3.fromRGB(70, 26, 26),
	Amber = Color3.fromRGB(74, 58, 22),
	Green = Color3.fromRGB(22, 62, 34),
}
local LAMPS = { "Red", "Amber", "Green" }

local POLE = Color3.fromRGB(58, 62, 74)
local HOUSING = Color3.fromRGB(34, 36, 44)
local SIGN_GREEN = Color3.fromRGB(36, 132, 84)

local HEAD_BOTTOM = 8.2 -- Y of the housing's bottom (cars are under 9 tall and never reach the curb)
local HEAD_HEIGHT = 3.2

-- Lights one lamp and dims the others.
function Signals.apply(head: Instance, state: string)
	for _, name in LAMPS do
		local lamp = head:FindFirstChild(name)
		if lamp and lamp:IsA("BasePart") then
			lamp.Color = if name == state then Signals.ON[name] else Signals.OFF[name]
		end
	end
	local housing = head:FindFirstChild("Housing")
	local light = housing and housing:FindFirstChildOfClass("PointLight")
	if light then
		light.Color = Signals.ON[state] or Signals.ON.Green
	end
end

-- A traffic-light pole whose foot is at (x, baseY, z).
function Signals.light(parent: Instance, name: string, x: number, baseY: number, z: number, phase: number): Model
	local m = CityParts.model(parent, name)
	CityParts.standing(m, "Base", Vector3.new(0.7, 0.3, 0.7), x, baseY, z, POLE)
	CityParts.pillar(m, "Pole", 0.45, HEAD_BOTTOM - baseY - 0.3, x, baseY + 0.3, z, POLE)

	local head = CityParts.model(m, "Head")
	local housing = CityParts.standing(
		head,
		"Housing",
		Vector3.new(1, HEAD_HEIGHT, 1),
		x,
		HEAD_BOTTOM,
		z,
		HOUSING,
		CityParts.trim()
	)
	CityParts.standing(
		head,
		"Cap",
		Vector3.new(1.25, 0.2, 1.25),
		x,
		HEAD_BOTTOM + HEAD_HEIGHT,
		z,
		C.Gold,
		CityParts.trim()
	)
	for i, lampName in LAMPS do
		local y = HEAD_BOTTOM + HEAD_HEIGHT - 0.55 - (i - 1) * 1.05
		CityParts.part(head, lampName, Vector3.new(1.3, 0.78, 0.78), CFrame.new(x, y, z), Signals.OFF[lampName], {
			material = Enum.Material.Neon,
			shape = Enum.PartType.Cylinder,
			canCollide = false,
			castShadow = false,
		})
	end
	local light = Instance.new("PointLight")
	light.Range = 9
	light.Brightness = 1.2
	light.Shadows = false
	light.Parent = housing

	head:SetAttribute("Phase", phase)
	Signals.apply(head, "Green")
	CollectionService:AddTag(head, Signals.TAG)
	return m
end

-- A green street-name blade centred on a pole at height y. `alongX` = the
-- blade runs east-west (readable from north and south).
function Signals.blade(parent: Instance, text: string, x: number, y: number, z: number, alongX: boolean): BasePart
	local size = if alongX then Vector3.new(3.8, 0.6, 0.12) else Vector3.new(0.12, 0.6, 3.8)
	local p = CityParts.part(parent, "StreetSign", size, CFrame.new(x, y, z), SIGN_GREEN, CityParts.trim())
	local faces = if alongX
		then { Enum.NormalId.Front, Enum.NormalId.Back }
		else { Enum.NormalId.Left, Enum.NormalId.Right }
	for _, face in faces do
		CityParts.sign(p, face, text, C.White)
	end
	return p
end

-- A plain sign post (no lights) with a Main Street blade and a cross-street blade.
function Signals.signPost(parent: Instance, x: number, baseY: number, z: number, crossName: string): Model
	local m = CityParts.model(parent, "StreetNamePost")
	CityParts.standing(m, "Base", Vector3.new(0.7, 0.3, 0.7), x, baseY, z, POLE)
	CityParts.pillar(m, "Pole", 0.35, 8.4 - baseY - 0.3, x, baseY + 0.3, z, POLE)
	Signals.blade(m, "Main Street", x, 7.4, z, true)
	Signals.blade(m, crossName, x, 8.05, z, false)
	return m
end

-- Zebra stripes across Main Street, centred on x (paint only, a hair above
-- the yellow centre dashes so they never flicker).
function Signals.crossing(parent: Instance, x: number, width: number): Model
	local r = Layout.Road
	local m = CityParts.model(parent, "Crossing")
	local zN = r.z - r.width / 2
	local bars = math.floor((r.width - 1) / 2)
	for i = 0, bars - 1 do
		local z = zN + 1.25 + i * 2 + 0.5
		CityParts.standing(m, "CrosswalkBar", Vector3.new(width, 0.04, 1.1), x, 0.13, z, C.White, CityParts.trim())
	end
	return m
end

return Signals
