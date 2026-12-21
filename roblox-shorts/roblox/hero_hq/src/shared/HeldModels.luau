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

---------------------------------------------------------------------------
-- Worn items (kind "Wear"): built around a body part's size, centred on the
-- origin with -Z as the front (the same as a character's torso). HeldService
-- moves them onto the body and welds them on.
---------------------------------------------------------------------------

local JACKET = Color3.fromRGB(255, 140, 52) -- warm orange
local JACKET_PUFF = Color3.fromRGB(236, 116, 36)
local JACKET_TRIM = Color3.fromRGB(40, 62, 124) -- navy
local ZIP = Color3.fromRGB(210, 214, 222)

-- Benji's puffy jacket body, fitted to a torso of size `t`.
local function puffyJacket(t: Vector3): Model
	local model = Instance.new("Model")
	model.Name = "PuffyJacket"
	local w, h, d = t.X, t.Y, t.Z
	local shellD = d + 0.35
	local body = part(model, "Body", Vector3.new(w + 0.3, h * 0.94, shellD), CFrame.new(0, -h * 0.03, 0), JACKET)
	model.PrimaryPart = body
	-- Three puffy bands around the middle.
	for i, f in { -0.3, 0, 0.3 } do
		part(model, "Puff" .. i, Vector3.new(w + 0.42, 0.24, d + 0.5), CFrame.new(0, h * f, 0), JACKET_PUFF)
	end
	-- Navy collar, hood rolled up behind the neck, and a zip down the front.
	part(model, "Collar", Vector3.new(w * 0.72, 0.36, d + 0.42), CFrame.new(0, h * 0.47, 0), JACKET_TRIM)
	part(model, "Hood", Vector3.new(w * 0.62, 0.5, 0.42), CFrame.new(0, h * 0.4, shellD / 2 + 0.18), JACKET_TRIM)
	part(model, "Zip", Vector3.new(0.09, h * 0.86, 0.05), CFrame.new(0, -h * 0.03, -shellD / 2 - 0.02), ZIP)
	part(model, "Hem", Vector3.new(w + 0.34, 0.2, d + 0.4), CFrame.new(0, -h * 0.48, 0), JACKET_TRIM)
	return model
end

-- A puffy sleeve cap for an upper arm of size `a` (it covers the top half).
local function puffySleeve(a: Vector3): Model
	local model = Instance.new("Model")
	model.Name = "PuffySleeve"
	local capH = a.Y * 0.55
	local cap = part(
		model,
		"Sleeve",
		Vector3.new(a.X + 0.3, capH, a.Z + 0.3),
		CFrame.new(0, a.Y / 2 - capH / 2 + 0.05, 0),
		JACKET
	)
	model.PrimaryPart = cap
	part(model, "Cuff", Vector3.new(a.X + 0.38, 0.2, a.Z + 0.38), CFrame.new(0, a.Y / 2 - capH + 0.12, 0), JACKET_TRIM)
	return model
end

HeldModels.wearBuilders = {
	PuffyJacket = { body = puffyJacket, sleeve = puffySleeve },
} :: { [string]: { body: (Vector3) -> Model, sleeve: ((Vector3) -> Model)? } }

-- Anchored preview of a worn item on a default-size (R6) body, for the
-- Collection screen. Returns nil for other ids.
local function buildWearPreview(itemId: string): Model?
	local spec = HeldModels.wearBuilders[itemId]
	if not spec then
		return nil
	end
	local model = spec.body(Vector3.new(2, 2, 1))
	if spec.sleeve then
		for _, side in { -1.5, 1.5 } do
			local sleeve = spec.sleeve(Vector3.new(1, 2, 1))
			sleeve:PivotTo(CFrame.new(side, 0, 0))
			for _, child in sleeve:GetChildren() do
				child.Parent = model
			end
			sleeve:Destroy()
		end
	end
	for _, d in model:GetDescendants() do
		if d:IsA("BasePart") then
			d.Anchored = true
		end
	end
	return model
end

function HeldModels.build(itemId: string, options: BuildOptions?): Model?
	local builder = HeldModels.builders[itemId]
	if not builder then
		return buildWearPreview(itemId)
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
