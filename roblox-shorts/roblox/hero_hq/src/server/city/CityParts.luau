--[[
	CityParts
	---------
	Small part helpers shared by the city modules (stage, welcome, play park,
	rooftop run, hoops). Every part is anchored and smooth, and is counted, so
	City can report how many parts it added.

	Nothing here uses asset ids. Every sign is original Brightville text.
]]

local CityParts = {}

CityParts.count = 0

export type Options = {
	material: Enum.Material?,
	shape: Enum.PartType?,
	className: string?,
	transparency: number?,
	castShadow: boolean?,
	canCollide: boolean?, -- default true
	canTouch: boolean?, -- default false (cheaper)
}

function CityParts.part(
	parent: Instance,
	name: string,
	size: Vector3,
	cframe: CFrame,
	color: Color3,
	options: Options?
): BasePart
	local opts = options or {}
	local p = Instance.new(opts.className or "Part") :: BasePart
	p.Name = name
	p.Size = size
	p.CFrame = cframe
	p.Color = color
	p.Material = opts.material or Enum.Material.SmoothPlastic
	p.Anchored = true
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if opts.shape and p:IsA("Part") then
		(p :: Part).Shape = opts.shape
	end
	if opts.transparency then
		p.Transparency = opts.transparency
	end
	if opts.castShadow ~= nil then
		p.CastShadow = opts.castShadow
	end
	p.CanCollide = opts.canCollide ~= false
	p.CanTouch = opts.canTouch == true
	p.Parent = parent
	CityParts.count += 1
	return p
end

-- Options for small trim: no collisions, no shadow.
function CityParts.trim(material: Enum.Material?): Options
	return { material = material, canCollide = false, castShadow = false }
end

-- A block whose bottom sits on y = baseY at (x, z).
function CityParts.standing(
	parent: Instance,
	name: string,
	size: Vector3,
	x: number,
	baseY: number,
	z: number,
	color: Color3,
	options: Options?
): BasePart
	return CityParts.part(parent, name, size, CFrame.new(x, baseY + size.Y / 2, z), color, options)
end

-- A vertical cylinder whose bottom is at baseY.
function CityParts.pillar(
	parent: Instance,
	name: string,
	diameter: number,
	height: number,
	x: number,
	baseY: number,
	z: number,
	color: Color3,
	options: Options?
): BasePart
	local opts: Options = table.clone(options or {})
	opts.shape = Enum.PartType.Cylinder
	return CityParts.part(
		parent,
		name,
		Vector3.new(height, diameter, diameter),
		CFrame.new(x, baseY + height / 2, z) * CFrame.Angles(0, 0, math.rad(90)),
		color,
		opts
	)
end

-- A flat disc whose top face is at y = top.
function CityParts.disc(
	parent: Instance,
	name: string,
	diameter: number,
	thickness: number,
	x: number,
	top: number,
	z: number,
	color: Color3,
	options: Options?
): BasePart
	local opts: Options = table.clone(options or {})
	opts.shape = Enum.PartType.Cylinder
	return CityParts.part(
		parent,
		name,
		Vector3.new(thickness, diameter, diameter),
		CFrame.new(x, top - thickness / 2, z) * CFrame.Angles(0, 0, math.rad(90)),
		color,
		opts
	)
end

-- A square rod between two points.
function CityParts.beam(
	parent: Instance,
	name: string,
	from: Vector3,
	to: Vector3,
	thickness: number,
	color: Color3,
	options: Options?
): BasePart
	return CityParts.part(
		parent,
		name,
		Vector3.new(thickness, thickness, (to - from).Magnitude),
		CFrame.lookAt((from + to) / 2, to),
		color,
		options
	)
end

function CityParts.model(parent: Instance, name: string): Model
	local m = Instance.new("Model")
	m.Name = name
	m.Parent = parent
	return m
end

-- Big bold text on one face of a part (one line, scaled to fit).
function CityParts.sign(part: BasePart, face: Enum.NormalId, text: string, textColor: Color3): TextLabel
	local gui = Instance.new("SurfaceGui")
	gui.Face = face
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 40
	gui.LightInfluence = 0
	gui.Parent = part
	local label = Instance.new("TextLabel")
	label.Name = "Label"
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextColor3 = textColor
	label.Text = text
	label.Parent = gui
	local pad = Instance.new("UIPadding")
	pad.PaddingLeft = UDim.new(0.04, 0)
	pad.PaddingRight = UDim.new(0.04, 0)
	pad.PaddingTop = UDim.new(0.08, 0)
	pad.PaddingBottom = UDim.new(0.08, 0)
	pad.Parent = label
	return label
end

-- A 3D sound on a part (only for ids already verified in Life.AUDIO).
function CityParts.sound(parent: Instance, name: string, id: number?, volume: number, maxDistance: number): Sound?
	if type(id) ~= "number" then
		return nil
	end
	local s = Instance.new("Sound")
	s.Name = name
	s.SoundId = "rbxassetid://" .. tostring(id)
	s.Volume = volume
	s.RollOffMode = Enum.RollOffMode.InverseTapered
	s.RollOffMinDistance = 10
	s.RollOffMaxDistance = maxDistance
	s.Parent = parent
	return s
end

return CityParts
