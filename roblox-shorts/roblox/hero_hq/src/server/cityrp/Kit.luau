--[[
	Kit (Hero Street)
	-----------------
	Small builders for Hero Street: boxes by bounds, walls with door gaps,
	window panes, ceiling lights, street lamps, trees, benches, chairs and
	sign boards. Everything goes through CityParts (anchored, smooth).

	Lights are collected in Kit.lights so CityRP can switch them with the
	clock (same rule as Decor's street lamps: DayNight.isNight).
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Layout = require(ReplicatedStorage.Shared.Layout)

local C = Layout.Colors
local Kit = {}

Kit.Colors = {
	Steel = Color3.fromRGB(70, 74, 90),
	Silver = Color3.fromRGB(190, 196, 206),
	Brick = Color3.fromRGB(186, 62, 50),
	BrickDark = Color3.fromRGB(150, 46, 40),
	Mint = Color3.fromRGB(120, 220, 180),
	MintSoft = Color3.fromRGB(196, 240, 222),
	Cream = Color3.fromRGB(255, 244, 222),
	Glass = Color3.fromRGB(150, 210, 255),
	Asphalt = Color3.fromRGB(58, 60, 70),
	Pink = Color3.fromRGB(255, 150, 196),
	Orange = Color3.fromRGB(255, 150, 60),
	Lime = Color3.fromRGB(150, 220, 80),
	Sky = Color3.fromRGB(110, 190, 255),
	Purple = Color3.fromRGB(170, 120, 230),
	Butter = Color3.fromRGB(255, 226, 130),
	Navy = Color3.fromRGB(40, 60, 130),
	WarmLight = Color3.fromRGB(255, 214, 150),
	Leaf = C.Leaf,
	Trunk = C.Trunk,
	White = C.White,
	Dark = C.Dark,
	Gold = C.Gold,
	Red = C.Red,
	Royal = C.Royal,
	Wood = C.Wood,
	Paving = C.Paving,
	Concrete = C.Concrete,
	Grass = C.Grass,
}
local K = Kit.Colors

export type Light = { bulb: BasePart, light: PointLight, outdoor: boolean }
Kit.lights = {} :: { Light }

local TRIM = CityParts.trim()

-- A part given by its world bounds.
function Kit.box(
	parent: Instance,
	name: string,
	x0: number,
	x1: number,
	y0: number,
	y1: number,
	z0: number,
	z1: number,
	color: Color3,
	options: CityParts.Options?
): BasePart
	return CityParts.part(
		parent,
		name,
		Vector3.new(x1 - x0, y1 - y0, z1 - z0),
		CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
		color,
		options
	)
end

-- Trim options with an optional material.
function Kit.trim(material: Enum.Material?): CityParts.Options
	return CityParts.trim(material)
end

export type Door = { c: number, w: number, h: number }

--[[
	A straight wall from the ground (y 0) to `h`.
	alongZ = true: the wall runs along Z (a west/east wall); t0..t1 is its X
	thickness and a0..a1 its Z extent. alongZ = false: it runs along X.
	Doors leave a gap (with a 0.4 threshold so the floor stays level) and a
	lintel above.
]]
function Kit.wall(
	parent: Instance,
	name: string,
	alongZ: boolean,
	t0: number,
	t1: number,
	a0: number,
	a1: number,
	h: number,
	color: Color3,
	doors: { Door }?,
	options: CityParts.Options?
)
	local function seg(segName: string, b0: number, b1: number, y0: number, y1: number, col: Color3, opts)
		if b1 - b0 < 0.05 or y1 - y0 < 0.05 then
			return
		end
		if alongZ then
			Kit.box(parent, segName, t0, t1, y0, y1, b0, b1, col, opts)
		else
			Kit.box(parent, segName, b0, b1, y0, y1, t0, t1, col, opts)
		end
	end
	local list = table.clone(doors or {})
	table.sort(list, function(a, b)
		return a.c < b.c
	end)
	local cursor = a0
	for _, d in list do
		local d0, d1 = d.c - d.w / 2, d.c + d.w / 2
		seg(name, cursor, d0, 0, h, color, options)
		seg(name .. "Lintel", d0, d1, d.h, h, color, options)
		seg("DoorStep", d0, d1, 0, 0.4, K.Concrete)
		cursor = d1
	end
	seg(name, cursor, a1, 0, h, color, options)
end

-- A glass pane (and a sill) on the outside face of a wall.
-- side: "W" / "E" (plane = x of the outer face) or "N" / "S" (plane = z).
function Kit.window(
	parent: Instance,
	side: string,
	plane: number,
	a0: number,
	a1: number,
	y0: number,
	y1: number,
	frame: Color3?
)
	local out = if side == "W" or side == "N" then -1 else 1
	local p0, p1 = plane, plane + 0.2 * out
	local q0, q1 = math.min(p0, p1), math.max(p0, p1)
	local opts = CityParts.trim(Enum.Material.Glass)
	opts.transparency = 0.25
	local s0, s1 = math.min(plane, plane + 0.5 * out), math.max(plane, plane + 0.5 * out)
	if side == "W" or side == "E" then
		Kit.box(parent, "Window", q0, q1, y0, y1, a0, a1, K.Glass, opts)
		Kit.box(parent, "Sill", s0, s1, y0 - 0.3, y0, a0 - 0.3, a1 + 0.3, frame or K.White, TRIM)
	else
		Kit.box(parent, "Window", a0, a1, y0, y1, q0, q1, K.Glass, opts)
		Kit.box(parent, "Sill", a0 - 0.3, a1 + 0.3, y0 - 0.3, y0, s0, s1, frame or K.White, TRIM)
	end
end

local function addLight(bulb: BasePart, range: number, brightness: number, outdoor: boolean)
	local light = Instance.new("PointLight")
	light.Name = "Glow"
	light.Range = range
	light.Brightness = brightness
	light.Color = K.WarmLight
	light.Shadows = false
	light.Enabled = not outdoor
	light.Parent = bulb
	table.insert(Kit.lights, { bulb = bulb, light = light, outdoor = outdoor })
end

-- A flat light panel hanging flush under a ceiling whose underside is at `ceilY`.
function Kit.ceilingLight(parent: Instance, x: number, z: number, ceilY: number)
	local p = Kit.box(parent, "LightPanel", x - 1.5, x + 1.5, ceilY - 0.3, ceilY, z - 1.5, z + 1.5, K.Cream, TRIM)
	addLight(p, 24, 0.7, false)
end

-- Street lamp. armX / armZ: the direction the lantern hangs out over.
function Kit.lamp(parent: Instance, x: number, baseY: number, z: number, armX: number, armZ: number)
	local m = CityParts.model(parent, "StreetLamp")
	local h = 11
	Kit.box(m, "Base", x - 0.7, x + 0.7, baseY, baseY + 0.8, z - 0.7, z + 0.7, K.Steel)
	CityParts.pillar(m, "Post", 0.5, h, x, baseY + 0.8, z, K.Steel)
	local top = baseY + 0.8 + h
	Kit.box(m, "Cap", x - 0.45, x + 0.45, top, top + 0.4, z - 0.45, z + 0.45, K.Gold, TRIM)
	local ax, az = x + armX * 1.2, z + armZ * 1.2
	CityParts.part(
		m,
		"Arm",
		Vector3.new(0.3, 0.3, 2.4),
		CFrame.lookAt(Vector3.new(ax, top - 0.4, az), Vector3.new(ax + armX, top - 0.4, az + armZ)),
		K.Steel,
		TRIM
	)
	local lx, lz = x + armX * 2.3, z + armZ * 2.3
	Kit.box(m, "Lantern", lx - 0.65, lx + 0.65, top - 0.8, top - 0.25, lz - 0.65, lz + 0.65, K.Steel, TRIM)
	local bulb = CityParts.part(
		m,
		"Bulb",
		Vector3.new(1, 1, 1),
		CFrame.new(lx, top - 1.3, lz),
		K.Cream,
		{ shape = Enum.PartType.Ball, canCollide = false, castShadow = false }
	)
	addLight(bulb, 20, 1.3, true)
	return m
end

-- A little exterior wall light (a box on a wall face) that glows at night.
function Kit.wallLight(parent: Instance, x0: number, x1: number, y0: number, z0: number, z1: number)
	local p = Kit.box(parent, "WallLight", x0, x1, y0, y0 + 0.8, z0, z1, K.Cream, TRIM)
	addLight(p, 16, 1, true)
	return p
end

-- A round tree: trunk and two leaf balls.
function Kit.tree(parent: Instance, x: number, baseY: number, z: number, s: number)
	local m = CityParts.model(parent, "Tree")
	CityParts.pillar(m, "Trunk", 1.3 * s, 6 * s, x, baseY, z, K.Trunk, { material = Enum.Material.Wood })
	local leafOpts = { shape = Enum.PartType.Ball, material = Enum.Material.LeafyGrass, canCollide = false }
	CityParts.part(m, "Leaves", Vector3.one * 7 * s, CFrame.new(x, baseY + 8 * s, z), K.Leaf, leafOpts)
	CityParts.part(
		m,
		"Leaves",
		Vector3.one * 4.6 * s,
		CFrame.new(x + 1.3 * s, baseY + 10.6 * s, z - 0.8 * s),
		K.Leaf:Lerp(K.White, 0.1),
		leafOpts
	)
	return m
end

-- A bench whose seat faces `yaw` (radians; 0 = sitter looks along -Z).
function Kit.bench(parent: Instance, x: number, baseY: number, z: number, yaw: number, color: Color3?)
	local m = CityParts.model(parent, "Bench")
	local cf = CFrame.new(x, baseY, z) * CFrame.Angles(0, yaw, 0)
	local wood = color or K.Wood
	CityParts.part(m, "Seat", Vector3.new(5, 0.4, 1.6), cf * CFrame.new(0, 1.8, 0), wood, { className = "Seat" })
	CityParts.part(m, "Back", Vector3.new(5, 1.6, 0.3), cf * CFrame.new(0, 2.8, 0.65), wood)
	for _, dx in { -2, 2 } do
		CityParts.part(m, "Leg", Vector3.new(0.4, 1.6, 1.4), cf * CFrame.new(dx, 0.8, 0), K.Steel)
	end
	return m
end

-- A chair (Seat + back) on the floor at baseY, facing `yaw`.
function Kit.chair(parent: Instance, x: number, baseY: number, z: number, yaw: number, color: Color3): Seat
	local cf = CFrame.new(x, baseY, z) * CFrame.Angles(0, yaw, 0)
	local seat = CityParts.part(parent, "Chair", Vector3.new(2, 1.6, 2), cf * CFrame.new(0, 0.8, 0), color, {
		className = "Seat",
	}) :: Seat
	CityParts.part(parent, "ChairBack", Vector3.new(2, 2, 0.4), cf * CFrame.new(0, 2.6, 0.8), color)
	return seat
end

-- A sign board with text on one face.
function Kit.signBoard(
	parent: Instance,
	name: string,
	x0: number,
	x1: number,
	y0: number,
	y1: number,
	z0: number,
	z1: number,
	face: Enum.NormalId,
	text: string,
	bg: Color3,
	fg: Color3
): BasePart
	local p = Kit.box(parent, name, x0, x1, y0, y1, z0, z1, bg, TRIM)
	CityParts.sign(p, face, text, fg)
	return p
end

-- A ProximityPrompt on a part.
function Kit.prompt(part: BasePart, action: string, object: string, distance: number?): ProximityPrompt
	local pp = Instance.new("ProximityPrompt")
	pp.ActionText = action
	pp.ObjectText = object
	pp.MaxActivationDistance = distance or 10
	pp.RequiresLineOfSight = false
	pp.HoldDuration = 0
	pp.Parent = part
	return pp
end

-- A vertical cylinder by centre/top helpers.
Kit.pillar = CityParts.pillar
Kit.disc = CityParts.disc
Kit.model = CityParts.model

return Kit
