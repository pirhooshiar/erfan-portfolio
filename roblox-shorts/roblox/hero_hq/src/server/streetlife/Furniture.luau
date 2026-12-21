--[[
	Furniture
	---------
	Street furniture for Main Street: bus shelters, fire hydrants, post boxes,
	bins, bike racks, newspaper-style boxes (no text) and planters.

	Every builder takes the foot point (x, baseY, z). Things that face the
	road face south (+Z) on the north side. Small trim never collides; bodies
	that people would bump into do. Shelter lights are tagged
	"StreetLifeGlow" and glow at night (StreetLife.init).
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Layout = require(ReplicatedStorage.Shared.Layout)

local C = Layout.Colors
local V = Vector3.new

local Furniture = {}

Furniture.GLOW_TAG = "StreetLifeGlow"

local P = {
	Steel = Color3.fromRGB(58, 62, 74),
	Glass = Color3.fromRGB(170, 215, 245),
	Cream = Color3.fromRGB(255, 244, 214),
	Navy = Color3.fromRGB(24, 44, 110),
	Soil = Color3.fromRGB(110, 78, 52),
	Lime = Color3.fromRGB(150, 220, 80),
	Pink = Color3.fromRGB(255, 150, 196),
	Orange = Color3.fromRGB(255, 150, 60),
	Purple = Color3.fromRGB(170, 120, 230),
	Mint = Color3.fromRGB(120, 220, 180),
	Slot = Color3.fromRGB(30, 30, 36),
	Window = Color3.fromRGB(60, 80, 110),
}

local trim = CityParts.trim
local ballOpts: CityParts.Options = { shape = Enum.PartType.Ball, canCollide = false, castShadow = false }

local function ball(parent: Instance, name: string, d: number, pos: Vector3, color: Color3): BasePart
	return CityParts.part(parent, name, V(d, d, d), CFrame.new(pos), color, ballOpts)
end

---------------------------------------------------------------------------
-- Bus shelter (north verge, open to the south). `signX` is where the
-- round "BUS" sign stands on the north curb.
---------------------------------------------------------------------------

local function routeBoard(part: BasePart, face: Enum.NormalId, stops: string)
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 50
	gui.LightInfluence = 0
	gui.Parent = part

	local title = Instance.new("TextLabel")
	title.Name = "Title"
	title.Size = UDim2.fromScale(0.94, 0.3)
	title.Position = UDim2.fromScale(0.03, 0.04)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.FredokaOne
	title.TextScaled = true
	title.TextColor3 = C.Gold
	title.Text = "BRIGHTVILLE BUS - ROUTE 1"
	title.Parent = gui

	local list = Instance.new("TextLabel")
	list.Name = "Stops"
	list.Size = UDim2.fromScale(0.94, 0.58)
	list.Position = UDim2.fromScale(0.03, 0.38)
	list.BackgroundTransparency = 1
	list.Font = Enum.Font.FredokaOne
	list.TextScaled = true
	list.TextWrapped = true
	list.TextColor3 = C.White
	list.Text = stops
	list.Parent = gui
end

function Furniture.busStop(parent: Instance, x: number, signX: number, stops: string): Model
	local m = CityParts.model(parent, "BusStop")
	local glass: CityParts.Options = { transparency = 0.4, castShadow = false }

	CityParts.standing(m, "Pad", V(8.8, 0.3, 4.2), x, 0, 67.6, C.Concrete)
	CityParts.standing(m, "BackPanel", V(8, 6.6, 0.25), x, 0.3, 65.9, P.Glass, glass)
	for _, s in { -1, 1 } do
		CityParts.standing(m, "SidePanel", V(0.25, 6.6, 3.1), x + s * 4, 0.3, 67.45, P.Glass, glass)
		CityParts.pillar(m, "Post", 0.35, 6.6, x + s * 4, 0.3, 69.15, C.Royal)
	end
	CityParts.standing(m, "Roof", V(9.2, 0.4, 4.4), x, 6.9, 67.5, C.Royal)
	CityParts.standing(m, "RoofTrim", V(9.2, 0.25, 0.3), x, 7.3, 69.55, C.Gold, trim())

	local lamp = CityParts.standing(m, "Light", V(6, 0.15, 0.6), x, 6.75, 67.6, P.Cream, trim())
	local light = Instance.new("PointLight")
	light.Range = 14
	light.Brightness = 1.2
	light.Color = Color3.fromRGB(255, 226, 170)
	light.Shadows = false
	light.Enabled = false
	light.Parent = lamp
	CollectionService:AddTag(lamp, Furniture.GLOW_TAG)

	-- Bench: a real Seat, facing the road (south).
	CityParts.part(m, "Bench", V(5, 0.35, 1.4), CFrame.new(x, 1.8, 66.9) * CFrame.Angles(0, math.pi, 0), C.Wood, {
		className = "Seat",
		material = Enum.Material.Wood,
	})
	for _, s in { -1, 1 } do
		CityParts.standing(m, "BenchLeg", V(0.3, 1.35, 1.2), x + s * 2.1, 0.3, 66.9, P.Steel)
	end

	local board = CityParts.part(m, "RouteBoard", V(5.2, 2.2, 0.12), CFrame.new(x, 4.95, 66.1), P.Navy, trim())
	routeBoard(board, Enum.NormalId.Back, stops)

	-- Round "BUS" sign on the curb.
	CityParts.pillar(m, "SignPole", 0.25, 7.2, signX, 0.44, 73.65, P.Steel)
	local sign = CityParts.part(
		m,
		"BusSign",
		V(0.15, 1.8, 1.8),
		CFrame.new(signX, 7.6, 73.65) * CFrame.Angles(0, math.rad(90), 0),
		C.Royal,
		{ shape = Enum.PartType.Cylinder, canCollide = false, castShadow = false }
	)
	CityParts.sign(sign, Enum.NormalId.Right, "BUS", C.White)
	CityParts.sign(sign, Enum.NormalId.Left, "BUS", C.White)
	return m
end

---------------------------------------------------------------------------
-- Small props
---------------------------------------------------------------------------

function Furniture.hydrant(parent: Instance, x: number, baseY: number, z: number): Model
	local m = CityParts.model(parent, "FireHydrant")
	CityParts.disc(m, "Foot", 1, 0.15, x, baseY + 0.15, z, P.Steel, trim())
	CityParts.pillar(m, "Body", 0.8, 1.5, x, baseY + 0.15, z, C.Red)
	ball(m, "Cap", 0.85, V(x, baseY + 1.65, z), C.Red)
	CityParts.part(
		m,
		"Nozzles",
		V(1.25, 0.35, 0.35),
		CFrame.new(x, baseY + 1.05, z),
		C.Gold,
		{ shape = Enum.PartType.Cylinder, canCollide = false, castShadow = false }
	)
	return m
end

function Furniture.postBox(parent: Instance, x: number, baseY: number, z: number): Model
	local m = CityParts.model(parent, "PostBox")
	CityParts.standing(m, "Foot", V(1.1, 0.2, 1.1), x, baseY, z, P.Steel)
	CityParts.standing(m, "Body", V(0.95, 2.1, 0.95), x, baseY + 0.2, z, C.Royal)
	CityParts.part(
		m,
		"Dome",
		V(0.95, 0.95, 0.95),
		CFrame.new(x, baseY + 2.3, z) * CFrame.Angles(0, math.rad(90), 0),
		C.Royal,
		{ shape = Enum.PartType.Cylinder, canCollide = false, castShadow = false }
	)
	CityParts.standing(m, "Slot", V(0.55, 0.1, 0.04), x, baseY + 1.75, z + 0.49, P.Slot, trim())
	return m
end

function Furniture.bin(parent: Instance, x: number, baseY: number, z: number, color: Color3): Model
	local m = CityParts.model(parent, "Bin")
	CityParts.pillar(m, "Body", 1.4, 2.1, x, baseY, z, color)
	CityParts.disc(m, "Band", 1.5, 0.2, x, baseY + 1.7, z, C.White, trim())
	CityParts.disc(m, "Lid", 1.6, 0.2, x, baseY + 2.3, z, P.Steel, trim())
	return m
end

-- A rack of three hoops (bikes park north-south).
function Furniture.bikeRack(parent: Instance, x: number, baseY: number, z: number): Model
	local m = CityParts.model(parent, "BikeRack")
	CityParts.standing(m, "Rail", V(4, 0.2, 0.3), x, baseY, z, P.Steel, trim())
	for i = -1, 1 do
		local hx = x + i * 1.3
		for _, s in { -1, 1 } do
			CityParts.standing(m, "HoopLeg", V(0.2, 1.6, 0.2), hx, baseY, z + s * 0.6, C.Gold, trim())
		end
		CityParts.standing(m, "HoopTop", V(0.2, 0.2, 1.4), hx, baseY + 1.6, z, C.Gold, trim())
	end
	return m
end

-- A newspaper-style box: a coloured box with a little window (no text).
function Furniture.paperBox(parent: Instance, x: number, baseY: number, z: number, color: Color3): Model
	local m = CityParts.model(parent, "PaperBox")
	CityParts.standing(m, "Stand", V(0.9, 0.5, 0.7), x, baseY, z, P.Steel)
	CityParts.standing(m, "Body", V(1.1, 1.5, 0.9), x, baseY + 0.5, z, color)
	CityParts.standing(m, "Window", V(0.8, 0.5, 0.05), x, baseY + 1.2, z + 0.47, P.Window, trim())
	return m
end

function Furniture.planter(parent: Instance, x: number, baseY: number, z: number, flower: Color3): Model
	local m = CityParts.model(parent, "Planter")
	CityParts.standing(m, "Box", V(2.6, 1.1, 2.6), x, baseY, z, C.Wood, { material = Enum.Material.Wood })
	CityParts.standing(m, "Soil", V(2.3, 0.1, 2.3), x, baseY + 1.1, z, P.Soil, trim())
	ball(m, "Bush", 2, V(x, baseY + 1.9, z), C.Leaf)
	ball(m, "Flowers", 0.9, V(x + 0.45, baseY + 2.6, z + 0.45), flower)
	return m
end

Furniture.FLOWERS = { P.Pink, P.Orange, P.Purple, C.Gold, P.Mint }
Furniture.BINS = { P.Lime, C.Royal }
Furniture.BOXES = { P.Orange, P.Mint, P.Purple, C.Red }

return Furniture
