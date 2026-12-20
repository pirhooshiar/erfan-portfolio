--[[
	PetModels
	---------
	Builds pet models from plain parts (no uploaded meshes needed).

	Used by:
	  * the server (PetService) to make the pet that follows a player, and
	  * the client (Collection screen) to show a spinning preview in a ViewportFrame.

	Every pet model has:
	  * PrimaryPart "Body" (every other part is welded to it),
	  * an Attachment "PetAlign" in Body (used by AlignPosition/AlignOrientation),
	  * a PointLight "Glow" in Body (off until the pet glows),
	  * parts with the attribute GlowPart = true and BaseColor = original colour,
	    so the glow effect knows what to tint gold and what colour to go back to.

	The pet faces -Z (its front), like characters do.
]]

local Geometry = require(script.Parent.Geometry)

export type BuildOptions = {
	anchored: boolean?, -- true for previews (ViewportFrame); false for real followers
}

local PetModels = {}

PetModels.GLOW_COLOR = Color3.fromRGB(255, 205, 60)

local function newPart(
	model: Model,
	body: BasePart?,
	spec: {
		name: string,
		className: string?,
		size: Vector3,
		cframe: CFrame,
		color: Color3,
		material: Enum.Material?,
		shape: Enum.PartType?,
		glow: boolean?,
	},
	anchored: boolean
): BasePart
	local part = Instance.new(spec.className or "Part") :: BasePart
	part.Name = spec.name
	part.Size = spec.size
	part.CFrame = spec.cframe
	part.Color = spec.color
	part.Material = spec.material or Enum.Material.SmoothPlastic
	if spec.shape and part:IsA("Part") then
		(part :: Part).Shape = spec.shape
	end
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.Anchored = anchored
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.CastShadow = false
	part.Massless = body ~= nil -- welded extras add no mass; Body carries it
	if spec.glow then
		part:SetAttribute("GlowPart", true)
		part:SetAttribute("BaseColor", spec.color)
	end
	part.Parent = model
	if body then
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = body
		weld.Part1 = part
		weld.Parent = part
	end
	return part
end

-- Gloom's Shadow Bat: a small dark bat with gold eyes.
local function buildShadowBat(anchored: boolean): Model
	local model = Instance.new("Model")
	model.Name = "ShadowBat"

	local batDark = Color3.fromRGB(46, 40, 64)
	local wingDark = Color3.fromRGB(34, 30, 50)
	local belly = Color3.fromRGB(78, 70, 100)
	local origin = CFrame.new()

	local body = newPart(model, nil, {
		name = "Body",
		shape = Enum.PartType.Ball,
		size = Vector3.new(1.2, 1.2, 1.2),
		cframe = origin,
		color = batDark,
		glow = true,
	}, anchored)
	-- Very light so the AlignPosition can move it without any jitter.
	body.CustomPhysicalProperties = PhysicalProperties.new(0.05, 0.3, 0, 1, 1)
	model.PrimaryPart = body

	newPart(model, body, {
		name = "Belly",
		shape = Enum.PartType.Ball,
		size = Vector3.new(0.85, 0.85, 0.85),
		cframe = origin * CFrame.new(0, -0.12, -0.24),
		color = belly,
	}, anchored)

	-- Gold eyes (Neon so they read as glowing even in the dark gym).
	for _, side in { -1, 1 } do
		newPart(model, body, {
			name = "Eye",
			shape = Enum.PartType.Ball,
			size = Vector3.new(0.26, 0.26, 0.26),
			cframe = origin * CFrame.new(0.22 * side, 0.14, -0.5),
			color = PetModels.GLOW_COLOR,
			material = Enum.Material.Neon,
		}, anchored)
	end

	-- Pointy ears: small triangles on top of the head.
	for _, side in { -1, 1 } do
		local earFrame = origin * CFrame.new(0.3 * side, 0.45, 0) * CFrame.Angles(0, 0, math.rad(-18 * side))
		for i, spec in Geometry.isoTriangle(earFrame, 0.18, 0.45, 0.12) do
			newPart(model, body, {
				name = "Ear" .. i,
				className = spec.className,
				size = spec.size,
				cframe = spec.cframe,
				color = batDark,
				glow = true,
			}, anchored)
		end
	end

	-- Wings: a flat top edge, sloping down to the body. Each is one wedge,
	-- plus a thin "finger" bar along the top edge.
	local wingSpan, wingDrop = 1.45, 0.85
	for _, side in { -1, 1 } do
		local outward = Vector3.new(side, 0, 0)
		local down = Vector3.new(0, -1, 0)
		local corner = Vector3.new(0.4 * side, 0.32, 0.05)
		local spec = Geometry.cornerWedge(origin, corner, down, outward, wingDrop, wingSpan, 0.08)
		newPart(model, body, {
			name = "Wing",
			className = spec.className,
			size = spec.size,
			cframe = spec.cframe,
			color = wingDark,
			glow = true,
		}, anchored)
		newPart(model, body, {
			name = "WingBone",
			size = Vector3.new(wingSpan, 0.1, 0.12),
			cframe = origin * CFrame.new(corner + outward * (wingSpan / 2) + Vector3.new(0, 0.02, 0)),
			color = batDark,
			glow = true,
		}, anchored)
	end

	-- A tiny friendly smile (two small fangs would be too spooky for a hero's pet).
	newPart(model, body, {
		name = "Smile",
		size = Vector3.new(0.26, 0.05, 0.05),
		cframe = origin * CFrame.new(0, -0.12, -0.6),
		color = Color3.fromRGB(240, 230, 220),
	}, anchored)

	-- The attachment the follow constraints use, and the glow light.
	local align = Instance.new("Attachment")
	align.Name = "PetAlign"
	align.Parent = body

	local light = Instance.new("PointLight")
	light.Name = "Glow"
	light.Color = PetModels.GLOW_COLOR
	light.Brightness = 0
	light.Range = 10
	light.Shadows = false
	light.Parent = body

	model.WorldPivot = body.CFrame
	return model
end

PetModels.builders = {
	ShadowBat = buildShadowBat,
} :: { [string]: (boolean) -> Model }

-- Returns a new pet model, or nil if there is no builder for this item id.
function PetModels.build(itemId: string, options: BuildOptions?): Model?
	local builder = PetModels.builders[itemId]
	if not builder then
		return nil
	end
	local anchored = options ~= nil and options.anchored == true
	return builder(anchored)
end

return PetModels
