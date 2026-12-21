--[[
	JobHats
	-------
	Free roleplay hats from the Job Center rack on Hero Street. Each hat is a
	few Parts built here (no assets). On a player they become a Model named
	"JobHat" under the character, welded to the Head (R6 and R15). One hat at
	a time: a new one replaces the old one, and the same one again takes it
	off. Not saved and not part of the Collection.

	The same shapes are used (anchored, bigger) for the rack's display hats.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Layout = require(ReplicatedStorage.Shared.Layout)

local C = Layout.Colors
local JobHats = {}

type Piece = {
	name: string,
	size: Vector3,
	cf: CFrame, -- relative to the hat origin (top centre of the head; -Z = front)
	color: Color3,
	ball: boolean?,
	cyl: boolean?,
}

export type HatKind = { id: string, label: string, pieces: { Piece } }

local UP = CFrame.Angles(0, 0, math.rad(90)) -- turns a cylinder upright

local function cyl(name: string, d: number, h: number, y0: number, color: Color3): Piece
	return {
		name = name,
		size = Vector3.new(h, d, d),
		cf = CFrame.new(0, y0 + h / 2, 0) * UP,
		color = color,
		cyl = true,
	}
end

local RED = Color3.fromRGB(214, 52, 46)
local MINT = Color3.fromRGB(110, 214, 186)
local NAVY = Color3.fromRGB(40, 60, 130)
local YELLOW = Color3.fromRGB(255, 204, 40)

-- Sizes are for a 1.2-stud-wide head; they scale with the real head.
JobHats.KINDS = {
	{
		id = "fire",
		label = "Firefighter Helmet",
		pieces = {
			cyl("Brim", 1.75, 0.1, -0.05, RED),
			cyl("Crown", 1.35, 0.55, 0.05, RED),
			{ name = "BackBrim", size = Vector3.new(1.3, 0.08, 0.5), cf = CFrame.new(0, 0, 0.85), color = RED },
			{ name = "Ridge", size = Vector3.new(0.16, 0.16, 1.2), cf = CFrame.new(0, 0.66, 0), color = RED },
			{ name = "Badge", size = Vector3.new(0.5, 0.45, 0.08), cf = CFrame.new(0, 0.38, -0.7), color = C.Gold },
		},
	},
	{
		id = "chef",
		label = "Chef Hat",
		pieces = {
			cyl("Band", 1.3, 0.5, -0.05, C.White),
			{ name = "Puff", size = Vector3.one * 1.6, cf = CFrame.new(0, 1.05, 0), color = C.White, ball = true },
		},
	},
	{
		id = "doctor",
		label = "Doctor Cap",
		pieces = {
			cyl("Cap", 1.3, 0.38, -0.05, MINT),
			{
				name = "HeartBadge",
				size = Vector3.new(0.4, 0.3, 0.06),
				cf = CFrame.new(0, 0.15, -0.67),
				color = Color3.fromRGB(255, 120, 170),
			},
		},
	},
	{
		id = "mail",
		label = "Mail Carrier Cap",
		pieces = {
			cyl("Crown", 1.3, 0.45, -0.05, NAVY),
			{ name = "Visor", size = Vector3.new(1, 0.08, 0.55), cf = CFrame.new(0, -0.02, -0.85), color = NAVY },
			{ name = "Badge", size = Vector3.new(0.38, 0.26, 0.06), cf = CFrame.new(0, 0.2, -0.67), color = C.Gold },
		},
	},
	{
		id = "builder",
		label = "Builder Hard Hat",
		pieces = {
			cyl("Brim", 1.6, 0.1, -0.05, YELLOW),
			cyl("Dome", 1.35, 0.55, 0.05, YELLOW),
			{ name = "Ridge", size = Vector3.new(0.2, 0.15, 1.25), cf = CFrame.new(0, 0.66, 0), color = YELLOW },
		},
	},
} :: { HatKind }

local byId: { [string]: HatKind } = {}
for _, k in JobHats.KINDS do
	byId[k.id] = k
end

-- Builds the hat's parts at `origin` (scaled by `s`). Returns the parts.
function JobHats.buildParts(kind: HatKind, parent: Instance, origin: CFrame, s: number, anchored: boolean): { BasePart }
	local parts = {}
	for _, piece in kind.pieces do
		local offset = piece.cf
		local scaled = CFrame.new(offset.Position * s) * offset.Rotation
		local cf = origin * scaled
		local p: BasePart
		if anchored then
			p = CityParts.part(parent, piece.name, piece.size * s, cf, piece.color, {
				shape = if piece.ball then Enum.PartType.Ball elseif piece.cyl then Enum.PartType.Cylinder else nil,
				canCollide = false,
				castShadow = false,
			})
		else
			local part = Instance.new("Part")
			part.Name = piece.name
			if piece.ball then
				part.Shape = Enum.PartType.Ball
			elseif piece.cyl then
				part.Shape = Enum.PartType.Cylinder
			end
			part.Size = piece.size * s
			part.CFrame = cf
			part.Color = piece.color
			part.Material = Enum.Material.SmoothPlastic
			part.TopSurface = Enum.SurfaceType.Smooth
			part.BottomSurface = Enum.SurfaceType.Smooth
			part.Anchored = false
			part.CanCollide = false
			part.CanTouch = false
			part.CanQuery = false
			part.Massless = true
			part.CastShadow = false
			part.Parent = parent
			p = part
		end
		table.insert(parts, p)
	end
	return parts
end

local function headScale(head: BasePart): number
	local sz = head.Size
	local w = math.min(sz.X, sz.Z)
	if sz.X > sz.Y * 1.5 then
		-- R6 head part (2 x 1 x 1) shows a head about 1.25 studs wide.
		w = sz.Y * 1.25
	end
	return math.clamp(w, 0.6, 3) / 1.2
end

function JobHats.remove(character: Model)
	local old = character:FindFirstChild("JobHat")
	if old then
		old:Destroy()
	end
end

-- Puts hat `id` on the character (or takes it off if it is already on).
-- Returns "on", "off" or nil when nothing happened.
function JobHats.toggle(character: Model, id: string): string?
	local kind = byId[id]
	if not kind then
		return nil
	end
	local head = character:FindFirstChild("Head")
	if not (head and head:IsA("BasePart")) then
		return nil
	end
	local old = character:FindFirstChild("JobHat")
	if old and old:GetAttribute("Kind") == id then
		old:Destroy()
		return "off"
	end
	if old then
		old:Destroy()
	end
	local s = headScale(head)
	local model = Instance.new("Model")
	model.Name = "JobHat"
	model:SetAttribute("Kind", id)
	local origin = head.CFrame * CFrame.new(0, head.Size.Y / 2 - 0.12 * s, 0)
	for _, p in JobHats.buildParts(kind, model, origin, s, false) do
		local weld = Instance.new("WeldConstraint")
		weld.Part0 = head
		weld.Part1 = p
		weld.Parent = p
	end
	model.Parent = character
	return "on"
end

return JobHats
