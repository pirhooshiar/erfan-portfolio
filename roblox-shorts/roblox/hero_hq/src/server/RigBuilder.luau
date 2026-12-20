--[[
	RigBuilder
	----------
	Builds a classic R6 character rig entirely from code (no assets needed),
	at any uniform scale, and lets you weld simple part "accessories" onto it.

	    local rig = RigBuilder.new("Blokko", rootCFrame, {
	        scale = 1,
	        colors = { head = skin, torso = red, leftArm = red, rightArm = red,
	                   leftLeg = blue, rightLeg = blue },
	    })
	    rig:add("Head", { name = "Hair", size = Vector3.new(1.3, 0.3, 1.3),
	                      offset = CFrame.new(0, 0.55, 0), color = brown })

	Offsets and sizes passed to `add` are in normal (scale = 1) studs; the
	builder scales them for you. The HumanoidRootPart is anchored, so NPCs
	stand still while their built-in idle animation plays.
]]

local Geometry = require(game:GetService("ReplicatedStorage").Shared.Geometry)

export type Colors = {
	head: Color3,
	torso: Color3,
	leftArm: Color3,
	rightArm: Color3,
	leftLeg: Color3,
	rightLeg: Color3,
}

export type AddSpec = {
	name: string,
	size: Vector3,
	offset: CFrame,
	color: Color3,
	material: Enum.Material?,
	shape: Enum.PartType?,
	className: string?,
	transparency: number?,
}

local RigBuilder = {}
RigBuilder.__index = RigBuilder

export type Rig = typeof(setmetatable(
	{} :: {
		model: Model,
		humanoid: Humanoid,
		root: BasePart,
		parts: { [string]: BasePart },
		motors: { [string]: Motor6D },
		scale: number,
	},
	RigBuilder
))

-- Standard R6 joint frames (scale 1).
local JOINTS = {
	{
		name = "RootJoint",
		parent = "HumanoidRootPart",
		part0 = "HumanoidRootPart",
		part1 = "Torso",
		c0 = CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0),
		c1 = CFrame.new(0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0),
	},
	{
		name = "Neck",
		parent = "Torso",
		part0 = "Torso",
		part1 = "Head",
		c0 = CFrame.new(0, 1, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0),
		c1 = CFrame.new(0, -0.5, 0, -1, 0, 0, 0, 0, 1, 0, 1, 0),
	},
	{
		name = "Right Shoulder",
		parent = "Torso",
		part0 = "Torso",
		part1 = "Right Arm",
		c0 = CFrame.new(1, 0.5, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0),
		c1 = CFrame.new(-0.5, 0.5, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0),
	},
	{
		name = "Left Shoulder",
		parent = "Torso",
		part0 = "Torso",
		part1 = "Left Arm",
		c0 = CFrame.new(-1, 0.5, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0),
		c1 = CFrame.new(0.5, 0.5, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0),
	},
	{
		name = "Right Hip",
		parent = "Torso",
		part0 = "Torso",
		part1 = "Right Leg",
		c0 = CFrame.new(1, -1, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0),
		c1 = CFrame.new(0.5, 1, 0, 0, 0, 1, 0, 1, 0, -1, 0, 0),
	},
	{
		name = "Left Hip",
		parent = "Torso",
		part0 = "Torso",
		part1 = "Left Leg",
		c0 = CFrame.new(-1, -1, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0),
		c1 = CFrame.new(-0.5, 1, 0, 0, 0, -1, 0, 1, 0, 1, 0, 0),
	},
}

-- Scales only the position part of a CFrame, keeping its rotation.
local function scaleCFrame(cf: CFrame, s: number): CFrame
	return CFrame.new(cf.Position * s) * cf.Rotation
end

local function bodyPart(name: string, size: Vector3, cf: CFrame, color: Color3, parent: Instance): Part
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.CFrame = cf
	part.Color = color
	part.Material = Enum.Material.SmoothPlastic
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CanCollide = false
	part.Anchored = false
	part.Parent = parent
	return part
end

-- rootCFrame: where the HumanoidRootPart goes (centre of the torso).
function RigBuilder.new(name: string, rootCFrame: CFrame, options: { scale: number?, colors: Colors }): Rig
	local s = options.scale or 1
	local colors = options.colors

	local model = Instance.new("Model")
	model.Name = name

	local parts: { [string]: BasePart } = {}

	local root = bodyPart("HumanoidRootPart", Vector3.new(2, 2, 1) * s, rootCFrame, colors.torso, model)
	root.Transparency = 1
	root.Anchored = true
	root.CanCollide = true -- so players bump into NPCs instead of walking through
	parts.HumanoidRootPart = root

	parts.Torso = bodyPart("Torso", Vector3.new(2, 2, 1) * s, rootCFrame, colors.torso, model)
	parts.Head = bodyPart("Head", Vector3.new(2, 1, 1) * s, rootCFrame * CFrame.new(0, 1.5 * s, 0), colors.head, model)
	parts["Right Arm"] =
		bodyPart("Right Arm", Vector3.new(1, 2, 1) * s, rootCFrame * CFrame.new(1.5 * s, 0, 0), colors.rightArm, model)
	parts["Left Arm"] =
		bodyPart("Left Arm", Vector3.new(1, 2, 1) * s, rootCFrame * CFrame.new(-1.5 * s, 0, 0), colors.leftArm, model)
	parts["Right Leg"] = bodyPart(
		"Right Leg",
		Vector3.new(1, 2, 1) * s,
		rootCFrame * CFrame.new(0.5 * s, -2 * s, 0),
		colors.rightLeg,
		model
	)
	parts["Left Leg"] = bodyPart(
		"Left Leg",
		Vector3.new(1, 2, 1) * s,
		rootCFrame * CFrame.new(-0.5 * s, -2 * s, 0),
		colors.leftLeg,
		model
	)

	-- Classic round head plus the classic smile (ships with every Roblox client).
	local mesh = Instance.new("SpecialMesh")
	mesh.MeshType = Enum.MeshType.Head
	mesh.Scale = Vector3.new(1.25, 1.25, 1.25)
	mesh.Parent = parts.Head
	local face = Instance.new("Decal")
	face.Name = "face"
	face.Texture = "rbxasset://textures/face.png"
	face.Face = Enum.NormalId.Front
	face.Parent = parts.Head

	local motors: { [string]: Motor6D } = {}
	for _, joint in JOINTS do
		local motor = Instance.new("Motor6D")
		motor.Name = joint.name
		motor.Part0 = parts[joint.part0]
		motor.Part1 = parts[joint.part1]
		motor.C0 = scaleCFrame(joint.c0, s)
		motor.C1 = scaleCFrame(joint.c1, s)
		motor.Parent = parts[joint.parent]
		motors[joint.name] = motor
	end

	local humanoid = Instance.new("Humanoid")
	humanoid.RigType = Enum.HumanoidRigType.R6
	humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.Viewer
	humanoid.NameDisplayDistance = 45
	humanoid.HealthDisplayType = Enum.HumanoidHealthDisplayType.AlwaysOff
	humanoid.BreakJointsOnDeath = false
	humanoid.RequiresNeck = false
	humanoid.Parent = model
	local animator = Instance.new("Animator")
	animator.Parent = humanoid

	model.PrimaryPart = root

	local self = setmetatable({
		model = model,
		humanoid = humanoid,
		root = root,
		parts = parts,
		motors = motors,
		scale = s,
	}, RigBuilder)
	return self
end

-- Welds a simple part onto a body part. `offset` is relative to that body part.
function RigBuilder.add(self: Rig, bodyPartName: string, spec: AddSpec): BasePart
	local attachTo = self.parts[bodyPartName]
	assert(attachTo, "Unknown body part: " .. bodyPartName)
	local s = self.scale

	local part = Instance.new(spec.className or "Part") :: BasePart
	part.Name = spec.name
	part.Size = spec.size * s
	part.CFrame = attachTo.CFrame * scaleCFrame(spec.offset, s)
	part.Color = spec.color
	part.Material = spec.material or Enum.Material.SmoothPlastic
	part.Transparency = spec.transparency or 0
	if spec.shape and part:IsA("Part") then
		(part :: Part).Shape = spec.shape
	end
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CanCollide = false
	part.CanTouch = false
	part.CanQuery = false
	part.Massless = true
	part.Anchored = false
	part.Parent = self.model

	local weld = Instance.new("WeldConstraint")
	weld.Part0 = attachTo
	weld.Part1 = part
	weld.Parent = part
	return part
end

-- Adds a five-pointed star on a body part. `frame` is relative to that body part,
-- and the star's face points along the frame's Z axis.
function RigBuilder.addStar(
	self: Rig,
	bodyPartName: string,
	name: string,
	frame: CFrame,
	outerR: number,
	innerR: number,
	color: Color3,
	material: Enum.Material?
): { BasePart }
	local created = {}
	for i, spec in Geometry.star(frame, outerR, innerR, 0.1) do
		table.insert(
			created,
			self:add(bodyPartName, {
				name = name .. i,
				className = spec.className,
				shape = spec.shape,
				size = spec.size,
				offset = spec.cframe,
				color = color,
				material = material,
			})
		)
	end
	return created
end

return RigBuilder
