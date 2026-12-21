--[[
	HeldModels
	----------
	Builders for "Held" items (things you hold in your hand as a Tool), all
	made from plain Parts: no meshes, no asset ids, no text.

	  HeldModels.build(itemId, { anchored = true })  -- preview (Collection screen)
	  HeldModels.build(itemId)                       -- tool body: parts welded to "Handle"

	The model's PrimaryPart is "Handle", a small grip centred on the origin with
	+Y pointing up. Everything else sits above it, so when the Tool is held the
	item stands up out of the player's fist.
]]

local HeldModels = {}

export type BuildOptions = { anchored: boolean? }

local RED = Color3.fromRGB(222, 46, 52)
local RED_DARK = Color3.fromRGB(178, 30, 38)
local WHITE = Color3.fromRGB(248, 248, 248)

local function part(model: Model, name: string, size: Vector3, cf: CFrame, color: Color3, shape: Enum.PartType?): Part
	local p = Instance.new("Part")
	p.Name = name
	p.Size = size
	p.CFrame = cf
	p.Color = color
	p.Material = Enum.Material.SmoothPlastic
	p.TopSurface = Enum.SurfaceType.Smooth
	p.BottomSurface = Enum.SurfaceType.Smooth
	if shape then
		p.Shape = shape
	end
	p.CanCollide = false
	p.CanTouch = false
	p.CanQuery = false
	p.Massless = true
	p.Parent = model
	return p
end

-- Kai's giant red foam finger: a big foam hand with one raised pointing finger.
local function foamFinger(): Model
	local S = 0.75 -- overall scale (the whole thing is about 3.5 studs tall)
	local function v(x: number, y: number, z: number): Vector3
		return Vector3.new(x, y, z) * S
	end
	local function at(x: number, y: number, z: number): CFrame
		return CFrame.new(v(x, y, z))
	end

	local model = Instance.new("Model")
	model.Name = "FoamFinger"
	local handle = part(model, "Handle", v(0.5, 1.4, 0.5), CFrame.new(), WHITE)
	model.PrimaryPart = handle
	-- White cuff where the hand goes in.
	part(model, "Cuff", v(1.6, 0.5, 0.95), at(0, 0.9, 0), WHITE)
	-- The foam palm (curled fist) and the knuckle row on top of it.
	part(model, "Palm", v(1.7, 1.7, 0.85), at(0, 1.95, 0), RED)
	part(model, "Knuckles", v(1.1, 0.45, 0.75), at(0.25, 2.95, 0.05), RED_DARK)
	-- Thumb on the side, tipped in a little.
	part(model, "Thumb", v(0.5, 0.95, 0.55), at(1.0, 2.15, 0) * CFrame.Angles(0, 0, math.rad(18)), RED)
	-- The big raised pointing finger with a round tip.
	part(model, "Finger", v(0.55, 2.0, 0.6), at(-0.5, 3.7, 0), RED)
	part(model, "FingerTip", v(0.6, 0.6, 0.6), at(-0.5, 4.7, 0), RED, Enum.PartType.Ball)
	-- A white stripe across the palm front and back (a design, not text).
	part(model, "StripeFront", v(1.72, 0.22, 0.05), at(0, 1.85, -0.45), WHITE)
	part(model, "StripeBack", v(1.72, 0.22, 0.05), at(0, 1.85, 0.45), WHITE)
	return model
end

HeldModels.builders = {
	FoamFinger = foamFinger,
} :: { [string]: () -> Model }

function HeldModels.build(itemId: string, options: BuildOptions?): Model?
	local builder = HeldModels.builders[itemId]
	if not builder then
		return nil
	end
	local model = builder()
	local anchored = options ~= nil and options.anchored == true
	local handle = model.PrimaryPart :: BasePart
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = anchored
			if not anchored and d ~= handle then
				local weld = Instance.new("WeldConstraint")
				weld.Part0 = handle
				weld.Part1 = d
				weld.Parent = d
			end
		end
	end
	return model
end

return HeldModels
