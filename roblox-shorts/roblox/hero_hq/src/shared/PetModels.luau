--[[
	PetModels
	---------
	Builds pet models: the real uploaded mesh when it loads, else plain parts.

	Used by:
	  * the server (PetService) to make the pet that follows a player, and
	  * the client (Collection screen) to show a spinning preview in a ViewportFrame.

	Every pet model has:
	  * PrimaryPart "Body" (every other part is welded to it),
	  * an Attachment "PetAlign" in Body (used by AlignPosition/AlignOrientation),
	  * a PointLight "Glow" in Body (off until the pet glows; brighter at
	    higher Glow levels, see applyGlowLevel),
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

--[[
	Real 3D meshes (uploaded through Open Cloud, owned by the game's creator).
	The server loads each one once at startup with InsertService and keeps a
	template in ReplicatedStorage.PetMeshes, so the client can clone it for the
	Collection preview. If a mesh fails to load, the part-built pet is used.
]]
PetModels.MESH_ASSETS = {
	ShadowBat = { assetId = 127603127312776, height = 2, yaw = 0 },
} :: { [string]: { assetId: number, height: number, yaw: number } }

local MESH_FOLDER = "PetMeshes"

-- Server only. Loads every mesh template into ReplicatedStorage.PetMeshes.
function PetModels.loadMeshes()
	local ReplicatedStorage = game:GetService("ReplicatedStorage")
	local InsertService = game:GetService("InsertService")
	local folder = ReplicatedStorage:FindFirstChild(MESH_FOLDER) or Instance.new("Folder")
	folder.Name = MESH_FOLDER
	folder.Parent = ReplicatedStorage
	for itemId, info in PetModels.MESH_ASSETS do
		local ok, result = pcall(function()
			return InsertService:LoadAsset(info.assetId)
		end)
		local mesh = ok and result and result:FindFirstChildWhichIsA("MeshPart", true)
		if mesh then
			local template = mesh:Clone()
			template.Name = itemId
			template.Parent = folder
		else
			warn("[PetModels] mesh for " .. itemId .. " did not load, using the part pet:", result)
		end
		if ok and result then
			result:Destroy()
		end
	end
	folder:SetAttribute("Loaded", true)
end

local function findTemplate(itemId: string): MeshPart?
	local ReplicatedStorage = game:GetService("ReplicatedStorage")
	local folder = ReplicatedStorage:FindFirstChild(MESH_FOLDER)
	if folder and not folder:GetAttribute("Loaded") then
		folder:GetAttributeChangedSignal("Loaded"):Wait()
	elseif not folder then
		folder = ReplicatedStorage:WaitForChild(MESH_FOLDER, 10)
		if folder and not folder:GetAttribute("Loaded") then
			folder:GetAttributeChangedSignal("Loaded"):Wait()
		end
	end
	local template = folder and folder:FindFirstChild(itemId)
	if template and template:IsA("MeshPart") then
		return template
	end
	return nil
end

-- Builds a pet from its real mesh, with the same parts the part-built pets have
-- (Body, PetAlign, Glow). Returns nil if there is no mesh.
local function buildFromMesh(itemId: string, anchored: boolean): Model?
	local info = PetModels.MESH_ASSETS[itemId]
	local template = info and findTemplate(itemId)
	if not info or not template then
		return nil
	end
	local model = Instance.new("Model")
	model.Name = itemId
	local body = template:Clone()
	body.Name = "Body"
	local scale = info.height / math.max(body.Size.Y, 0.01)
	body.Size = body.Size * scale
	body.CFrame = CFrame.Angles(0, info.yaw, 0)
	body.Anchored = anchored
	body.CanCollide = false
	body.CanQuery = false
	body.CanTouch = false
	body.Massless = false
	body.CastShadow = true
	body.CustomPhysicalProperties = PhysicalProperties.new(0.05, 0.3, 0, 1, 1)
	body.Parent = model
	model.PrimaryPart = body

	local align = Instance.new("Attachment")
	align.Name = "PetAlign"
	align.CFrame = CFrame.Angles(0, -info.yaw, 0)
	align.Parent = body

	local light = Instance.new("PointLight")
	light.Name = "Glow"
	light.Color = PetModels.GLOW_COLOR
	light.Brightness = 0
	light.Range = 12
	light.Shadows = false
	light.Parent = body

	model.WorldPivot = CFrame.new(body.Position)
	return model
end

--[[
	Glow levels (Glow Quests). Works on any pet, including the uploaded MeshPart
	"Body" that has no GlowPart parts, because every effect sits on Body:
	  1  gray            no effects
	  2  faint gold edge a thin gold Highlight outline, soft light
	  3  gold sparkles   + sparkle particles, brighter light
	  4  gold trail      + a gold Trail behind the pet
	  5  fully cheered   + a gold fill on the Highlight and a bigger, brighter aura
	The PointLight "Glow" gets a BaseBrightness attribute; the jump flash in
	PetService fades back to it instead of to 0.
	Calling it again with a new level replaces the old effects.
]]
local EFFECT_PREFIX = "HeroGlow_"
local LEVEL_LIGHT = { 0, 0.5, 1, 1.4, 2.2 }
local LEVEL_RANGE = { 10, 9, 11, 13, 16 }
local LEVEL_SPARKLE_RATE = { 0, 0, 5, 9, 18 }

function PetModels.applyGlowLevel(model: Model, level: number)
	local body = model.PrimaryPart
	if not body then
		return
	end
	level = math.clamp(math.floor(level), 1, #LEVEL_LIGHT)
	model:SetAttribute("GlowLevel", level)

	for _, child in model:GetDescendants() do
		if string.sub(child.Name, 1, #EFFECT_PREFIX) == EFFECT_PREFIX then
			child:Destroy()
		end
	end

	local light = body:FindFirstChild("Glow")
	if light and light:IsA("PointLight") then
		light:SetAttribute("BaseBrightness", LEVEL_LIGHT[level])
		light.Brightness = LEVEL_LIGHT[level]
		light.Range = LEVEL_RANGE[level]
	end

	if level >= 2 then
		local highlight = Instance.new("Highlight")
		highlight.Name = EFFECT_PREFIX .. "Edge"
		highlight.DepthMode = Enum.HighlightDepthMode.Occluded
		highlight.OutlineColor = PetModels.GLOW_COLOR
		highlight.OutlineTransparency = if level == 2 then 0.55 else 0.2
		highlight.FillColor = PetModels.GLOW_COLOR
		highlight.FillTransparency = if level >= 5 then 0.78 else 1
		highlight.Parent = model -- adorns its parent model
	end

	if level >= 3 then
		local sparkles = Instance.new("ParticleEmitter")
		sparkles.Name = EFFECT_PREFIX .. "Sparkles"
		sparkles.Texture = "rbxasset://textures/particles/sparkles_main.dds"
		sparkles.Color = ColorSequence.new(PetModels.GLOW_COLOR, Color3.fromRGB(255, 245, 200))
		sparkles.LightEmission = 1
		sparkles.Size = NumberSequence.new({
			NumberSequenceKeypoint.new(0, 0.1),
			NumberSequenceKeypoint.new(0.3, if level >= 5 then 0.45 else 0.32),
			NumberSequenceKeypoint.new(1, 0),
		})
		sparkles.Transparency = NumberSequence.new(0.1, 1)
		sparkles.Lifetime = NumberRange.new(0.7, 1.3)
		sparkles.Speed = NumberRange.new(0.6, 1.8)
		sparkles.SpreadAngle = Vector2.new(180, 180)
		sparkles.RotSpeed = NumberRange.new(-90, 90)
		sparkles.Rate = LEVEL_SPARKLE_RATE[level]
		sparkles.Parent = body
	end

	if level >= 4 then
		local half = math.max(body.Size.Y * 0.3, 0.3)
		local top = Instance.new("Attachment")
		top.Name = EFFECT_PREFIX .. "TrailTop"
		top.Position = Vector3.new(0, half, 0)
		top.Parent = body
		local bottom = Instance.new("Attachment")
		bottom.Name = EFFECT_PREFIX .. "TrailBottom"
		bottom.Position = Vector3.new(0, -half, 0)
		bottom.Parent = body
		local trail = Instance.new("Trail")
		trail.Name = EFFECT_PREFIX .. "Trail"
		trail.Attachment0 = top
		trail.Attachment1 = bottom
		trail.Color = ColorSequence.new(PetModels.GLOW_COLOR, Color3.fromRGB(255, 240, 170))
		trail.Transparency = NumberSequence.new(0.25, 1)
		trail.Lifetime = if level >= 5 then 0.7 else 0.45
		trail.MinLength = 0.05
		trail.LightEmission = 1
		trail.FaceCamera = true
		trail.WidthScale = NumberSequence.new(1, 0.2)
		trail.Parent = body
	end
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
	return buildFromMesh(itemId, anchored) or builder(anchored)
end

return PetModels
