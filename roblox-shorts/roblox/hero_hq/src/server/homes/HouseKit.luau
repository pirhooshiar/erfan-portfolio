--[[
	HouseKit
	--------
	Builds one Maple Lane house (three original designs) with a walk-in
	interior, front lawn, fence, mailbox and a maple tree.

	Every house is built in its own local frame `base`:
	  * local +Z points out of the front door, toward the street
	  * the front wall's outside face is at z = 0, the house runs to z = -D
	  * the lot's front edge (the sidewalk) is at z = lawn depth L

	Designs:
	  Cottage    one storey, gable roof, door in the middle
	  TwoStorey  two floors with a gentle staircase, side-gable roof
	  Modern     one tall storey, flat roof with an overhang, big window

	Doors are open gaps (7 studs wide, 8 high). Nothing here ever locks.
	Wall parts carry the attribute Paintable = true so Homes can repaint them.
	Nothing uses asset ids or images; the TV picture is plain Frames.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local CityParts = require(script.Parent.Parent.city.CityParts)
local Layout = require(ReplicatedStorage.Shared.Layout)

local C = Layout.Colors
local part = CityParts.part

local HouseKit = {}

-- The six wall colours the Paint prompt cycles through.
HouseKit.PALETTE = {
	Color3.fromRGB(250, 238, 214), -- cream
	Color3.fromRGB(168, 208, 246), -- sky
	Color3.fromRGB(170, 228, 196), -- mint
	Color3.fromRGB(255, 196, 168), -- peach
	Color3.fromRGB(206, 186, 240), -- lavender
	Color3.fromRGB(255, 228, 140), -- butter
}

HouseKit.FOR_RENT = "For rent: free!"

local GLASS = Color3.fromRGB(190, 228, 255)
local FLOOR = Color3.fromRGB(196, 150, 100)
local LAWN = Color3.fromRGB(118, 200, 96)
local PATH = Color3.fromRGB(214, 206, 192)
local FENCE = Color3.fromRGB(250, 250, 246)
local STEEL = Color3.fromRGB(110, 116, 128)
local AUTUMN = {
	Color3.fromRGB(232, 112, 40),
	Color3.fromRGB(206, 62, 46),
	Color3.fromRGB(246, 182, 52),
	Color3.fromRGB(220, 90, 60),
}

local TRIM = CityParts.trim()

export type Design = "Cottage" | "TwoStorey" | "Modern"

export type Options = {
	id: number,
	design: Design,
	paint: number, -- index into PALETTE
	roof: Color3,
	accent: Color3,
	couch: Color3,
	blanket: Color3,
	lawn: number?, -- lawn depth L (front wall to sidewalk), default 18
	lawnHalf: number?, -- half width of lawn and fence, default 16
	tvScene: number?,
}

type Ctx = {
	model: Model,
	base: CFrame,
	wallColor: Color3,
}

type Opening = { a: number, b: number, y0: number, y1: number, glass: boolean? }

---------------------------------------------------------------------------
-- Small helpers (all in a local frame)
---------------------------------------------------------------------------

-- A box from two corners in `frame`'s space.
local function blk(
	parent: Instance,
	name: string,
	frame: CFrame,
	x0: number,
	x1: number,
	y0: number,
	y1: number,
	z0: number,
	z1: number,
	color: Color3,
	options: CityParts.Options?
): BasePart
	return part(
		parent,
		name,
		Vector3.new(math.abs(x1 - x0), math.abs(y1 - y0), math.abs(z1 - z0)),
		frame * CFrame.new((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
		color,
		options
	)
end

local function ballAt(parent: Instance, name: string, diameter: number, pos: Vector3, color: Color3): BasePart
	return part(parent, name, Vector3.new(diameter, diameter, diameter), CFrame.new(pos), color, {
		shape = Enum.PartType.Ball,
		castShadow = false,
	})
end

-- One wall with door and window openings. `alongX` walls run along local X
-- (front/back); the others run along local Z (sides). `t0..t1` is the
-- thickness range on the other axis.
local function wallRun(
	ctx: Ctx,
	alongX: boolean,
	from: number,
	to: number,
	t0: number,
	t1: number,
	yb: number,
	yt: number,
	openings: { Opening }
)
	local function piece(a: number, b: number, y0: number, y1: number)
		if b - a < 0.05 or y1 - y0 < 0.05 then
			return
		end
		local p = if alongX
			then blk(ctx.model, "Wall", ctx.base, a, b, y0, y1, t0, t1, ctx.wallColor)
			else blk(ctx.model, "Wall", ctx.base, t0, t1, y0, y1, a, b, ctx.wallColor)
		p:SetAttribute("Paintable", true)
	end
	table.sort(openings, function(p: Opening, q: Opening)
		return p.a < q.a
	end)
	local cursor = from
	local mid = (t0 + t1) / 2
	for _, op in openings do
		piece(cursor, op.a, yb, yt)
		piece(op.a, op.b, yb, op.y0)
		piece(op.a, op.b, op.y1, yt)
		if op.glass then
			local glassOpts: CityParts.Options = { transparency = 0.55, castShadow = false }
			if alongX then
				blk(
					ctx.model,
					"WindowGlass",
					ctx.base,
					op.a,
					op.b,
					op.y0,
					op.y1,
					mid - 0.15,
					mid + 0.15,
					GLASS,
					glassOpts
				)
			else
				blk(
					ctx.model,
					"WindowGlass",
					ctx.base,
					mid - 0.15,
					mid + 0.15,
					op.y0,
					op.y1,
					op.a,
					op.b,
					GLASS,
					glassOpts
				)
			end
		end
		cursor = op.b
	end
	piece(cursor, to, yb, yt)
end

local function door(a: number, b: number): Opening
	return { a = a, b = b, y0 = 0.6, y1 = 8.6 }
end

local function win(a: number, b: number, y0: number, y1: number): Opening
	return { a = a, b = b, y0 = y0, y1 = y1, glass = true }
end

-- A frame for furniture: origin on the floor at (x, y, z), turned by yaw.
-- Furniture "fronts" face the frame's -Z (where a seated player looks).
local function spot(ctx: Ctx, x: number, y: number, z: number, yaw: number): CFrame
	return ctx.base * CFrame.new(x, y, z) * CFrame.Angles(0, yaw, 0)
end

---------------------------------------------------------------------------
-- Furniture
---------------------------------------------------------------------------

local function couch(ctx: Ctx, f: CFrame, color: Color3)
	local m = CityParts.model(ctx.model, "Couch")
	blk(m, "CouchSeat", f, -2.6, 0, 0, 1.6, -1.2, 1.0, color, { className = "Seat" })
	blk(m, "CouchSeat", f, 0, 2.6, 0, 1.6, -1.2, 1.0, color, { className = "Seat" })
	blk(m, "CouchBack", f, -3.1, 3.1, 0, 3.4, 1.0, 1.8, color)
	blk(m, "CouchArm", f, -3.1, -2.6, 0, 2.4, -1.2, 1.0, color)
	blk(m, "CouchArm", f, 2.6, 3.1, 0, 2.4, -1.2, 1.0, color)
end

local SCENES = {
	{ sky = Color3.fromRGB(120, 196, 255), sun = Color3.fromRGB(255, 220, 80), hill = Color3.fromRGB(110, 200, 90) },
	{ sky = Color3.fromRGB(255, 160, 110), sun = Color3.fromRGB(255, 240, 150), hill = Color3.fromRGB(150, 110, 200) },
	{ sky = Color3.fromRGB(60, 60, 130), sun = Color3.fromRGB(245, 245, 255), hill = Color3.fromRGB(70, 150, 120) },
}

-- A cartoon landscape (shapes only, no text) on the TV screen.
local function tvPicture(screen: BasePart, scene: number)
	local s = SCENES[(scene - 1) % #SCENES + 1]
	local gui = Instance.new("SurfaceGui")
	gui.Name = "Picture"
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 30
	gui.LightInfluence = 0
	gui.Parent = screen
	local function frame(parent: Instance, pos: UDim2, size: UDim2, color: Color3, round: boolean?): Frame
		local f = Instance.new("Frame")
		f.Position = pos
		f.Size = size
		f.BackgroundColor3 = color
		f.BorderSizePixel = 0
		f.Parent = parent
		if round then
			local c = Instance.new("UICorner")
			c.CornerRadius = UDim.new(0.5, 0)
			c.Parent = f
		end
		return f
	end
	local sky = frame(gui, UDim2.fromScale(0.04, 0.06), UDim2.fromScale(0.92, 0.88), s.sky)
	sky.ClipsDescendants = true
	local sun = frame(sky, UDim2.fromScale(0.68, 0.1), UDim2.fromScale(0.18, 0.3), s.sun, true)
	local aspect = Instance.new("UIAspectRatioConstraint")
	aspect.AspectRatio = 1
	aspect.Parent = sun
	frame(sky, UDim2.fromScale(-0.15, 0.55), UDim2.fromScale(0.75, 0.9), s.hill, true)
	frame(sky, UDim2.fromScale(0.4, 0.62), UDim2.fromScale(0.8, 0.9), s.hill:Lerp(Color3.new(1, 1, 1), 0.2), true)
	-- A little house on the hill.
	frame(sky, UDim2.fromScale(0.2, 0.5), UDim2.fromScale(0.12, 0.16), Color3.fromRGB(255, 250, 240))
	frame(sky, UDim2.fromScale(0.18, 0.42), UDim2.fromScale(0.16, 0.09), Color3.fromRGB(210, 70, 60))
	frame(sky, UDim2.fromScale(0.245, 0.58), UDim2.fromScale(0.03, 0.08), Color3.fromRGB(120, 80, 50))
end

local function tv(ctx: Ctx, f: CFrame, scene: number)
	local m = CityParts.model(ctx.model, "TV")
	blk(m, "TVCabinet", f, -2.6, 2.6, 0, 2, -0.8, 0.8, C.Wood)
	local screen = blk(m, "TVScreen", f, -2.8, 2.8, 2, 5.4, -0.15, 0.15, C.Dark)
	tvPicture(screen, scene)
end

local function kitchen(ctx: Ctx, counterAt: CFrame, fridgeAt: CFrame?)
	local m = CityParts.model(ctx.model, "Kitchen")
	blk(m, "Counter", counterAt, -2.9, 2.9, 0, 3, -1, 1, C.White)
	blk(m, "CounterTop", counterAt, -3, 3, 3, 3.3, -1.1, 1.1, Color3.fromRGB(150, 156, 170))
	blk(m, "Sink", counterAt, -0.8, 0.8, 3.3, 3.36, -0.6, 0.4, STEEL, TRIM)
	if fridgeAt then
		blk(m, "Fridge", fridgeAt, -1.3, 1.3, 0, 6.4, -1.2, 1.2, Color3.fromRGB(236, 240, 246))
	end
end

-- Bed: head at the frame's +Z, a player sitting on it looks toward the foot.
local function bed(ctx: Ctx, f: CFrame, blanket: Color3)
	local m = CityParts.model(ctx.model, "Bed")
	blk(m, "BedFrame", f, -2, 2, 0, 1, -3.5, 3.5, C.Wood)
	blk(m, "BedBlanket", f, -1.8, 1.8, 1, 1.8, -3.3, 3.1, blanket, { className = "Seat" })
	blk(m, "Headboard", f, -2.1, 2.1, 0, 3.4, 3.1, 3.5, C.Wood)
	blk(m, "Pillow", f, -1.3, 1.3, 1.8, 2.3, 1.8, 2.9, C.White, TRIM)
end

local function rug(ctx: Ctx, f: CFrame, w: number, d: number, color: Color3)
	blk(ctx.model, "Rug", f, -w / 2, w / 2, 0, 0.05, -d / 2, d / 2, color, TRIM)
end

-- The paint can by the door holds the owner's Paint prompt.
local function paintCan(ctx: Ctx, x: number, y: number, z: number, accent: Color3)
	local m = CityParts.model(ctx.model, "PaintCan")
	local pos = (ctx.base * CFrame.new(x, y, z)).Position
	local body = CityParts.pillar(m, "PaintCanBody", 1.6, 1.5, pos.X, pos.Y, pos.Z, accent)
	CityParts.pillar(m, "PaintLid", 1.7, 0.2, pos.X, pos.Y + 1.5, pos.Z, ctx.wallColor, TRIM)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "PaintPrompt"
	prompt.ActionText = "Paint"
	prompt.ObjectText = "Wall colour"
	prompt.HoldDuration = 0
	prompt.MaxActivationDistance = 9
	prompt.RequiresLineOfSight = false
	prompt.Parent = body
end

---------------------------------------------------------------------------
-- Outside: lawn, path, fence, mailbox, tree
---------------------------------------------------------------------------

local function fenceSegment(ctx: Ctx, a: number, b: number, z: number)
	if b - a < 1 then
		return
	end
	local posts = { a, b }
	if b - a > 9 then
		table.insert(posts, (a + b) / 2)
	end
	for _, x in posts do
		blk(ctx.model, "FencePost", ctx.base, x - 0.25, x + 0.25, 0, 2.8, z - 0.25, z + 0.25, FENCE)
	end
	for _, y in { 1.0, 2.2 } do
		blk(ctx.model, "FenceRail", ctx.base, a, b, y, y + 0.3, z - 0.1, z + 0.1, FENCE)
	end
end

local function mailbox(ctx: Ctx, x: number, z: number, color: Color3)
	local m = CityParts.model(ctx.model, "Mailbox")
	blk(m, "MailboxPost", ctx.base, x - 0.25, x + 0.25, 0, 3.4, z - 0.25, z + 0.25, C.Wood)
	local box = blk(m, "MailboxBox", ctx.base, x - 1.1, x + 1.1, 3.4, 4.8, z - 0.7, z + 0.7, color)
	blk(m, "MailboxFlag", ctx.base, x + 1.1, x + 1.25, 4.0, 5.3, z - 0.1, z + 0.35, C.Red, TRIM)
	local plate = blk(m, "NamePlate", ctx.base, x - 2.4, x + 2.4, 4.8, 6.2, z - 0.1, z + 0.1, FENCE)
	CityParts.sign(plate, Enum.NormalId.Back, HouseKit.FOR_RENT, C.Dark)
	CityParts.sign(plate, Enum.NormalId.Front, HouseKit.FOR_RENT, C.Dark)
	local prompt = Instance.new("ProximityPrompt")
	prompt.Name = "MoveInPrompt"
	prompt.ActionText = "Move in"
	prompt.ObjectText = "Maple Lane home"
	prompt.HoldDuration = 0.4
	prompt.MaxActivationDistance = 10
	prompt.RequiresLineOfSight = false
	prompt.Parent = box
end

-- A maple tree in autumn colours (world position on the ground).
function HouseKit.mapleTree(parent: Instance, x: number, baseY: number, z: number, seed: number)
	local m = CityParts.model(parent, "MapleTree")
	CityParts.pillar(m, "Trunk", 1.4, 7, x, baseY, z, C.Trunk)
	local a = AUTUMN[seed % #AUTUMN + 1]
	local b = AUTUMN[(seed + 2) % #AUTUMN + 1]
	ballAt(m, "Leaves", 8, Vector3.new(x, baseY + 9, z), a)
	ballAt(m, "Leaves", 5.5, Vector3.new(x + 1.4, baseY + 12.2, z - 0.8), b)
end

local function yard(ctx: Ctx, opts: Options, pathX: number, porchA: number, porchB: number)
	local L = opts.lawn or 18
	local half = opts.lawnHalf or 16
	blk(ctx.model, "Lawn", ctx.base, -half, half, 0, 0.08, 0, L, LAWN, TRIM)
	blk(ctx.model, "Porch", ctx.base, porchA - 1, porchB + 1, 0, 0.3, 0, 2.5, PATH)
	blk(ctx.model, "Path", ctx.base, pathX - 1.5, pathX + 1.5, 0, 0.25, 2.5, L, PATH, { castShadow = false })
	local fz = L - 2.5
	fenceSegment(ctx, -half, pathX - 2, fz)
	fenceSegment(ctx, pathX + 2, half, fz)
	mailbox(ctx, pathX + 3.2, L - 0.9, opts.accent)
	local treeX = if pathX >= 0 then -half + 4.5 else half - 4.5
	local p = (ctx.base * CFrame.new(treeX, 0, 8)).Position
	HouseKit.mapleTree(ctx.model, p.X, 0, p.Z, opts.id)
end

---------------------------------------------------------------------------
-- Designs
---------------------------------------------------------------------------

local function wedge(parent: Instance, name: string, size: Vector3, cf: CFrame, color: Color3)
	return part(parent, name, size, cf, color, { className = "WedgePart" })
end

local function cottage(ctx: Ctx, opts: Options)
	local b = ctx.base
	local H = 11
	blk(ctx.model, "Floor", b, -10, 10, 0, 0.6, -19, -1, FLOOR)
	wallRun(ctx, true, -11, 11, -1, 0, 0, H, { door(-3.5, 3.5), win(-9, -5.5, 3.6, 7.6), win(5.5, 9, 3.6, 7.6) })
	wallRun(ctx, true, -11, 11, -20, -19, 0, H, { win(-2, 2, 3.6, 7.6) })
	wallRun(ctx, false, -19, -1, -11, -10, 0, H, { win(-15, -11, 3.6, 7.6) })
	wallRun(ctx, false, -19, -1, 10, 11, 0, H, { win(-15, -11, 3.6, 7.6) })
	-- Gable roof, ridge along X.
	wedge(
		ctx.model,
		"Roof",
		Vector3.new(24, 6, 11),
		b * CFrame.new(0, H + 3, -4.5) * CFrame.Angles(0, math.pi, 0),
		opts.roof
	)
	wedge(ctx.model, "Roof", Vector3.new(24, 6, 11), b * CFrame.new(0, H + 3, -15.5), opts.roof)
	-- Inside.
	tv(ctx, spot(ctx, -6, 0.6, -18.2, math.pi), opts.tvScene or 1)
	rug(ctx, spot(ctx, -6, 0.6, -13.6, 0), 6, 5, opts.accent)
	couch(ctx, spot(ctx, -6, 0.6, -9.2, 0), opts.couch)
	kitchen(ctx, spot(ctx, 4.3, 0.6, -17.85, math.pi), spot(ctx, 8.6, 0.6, -17.7, math.pi))
	bed(ctx, spot(ctx, 6.3, 0.6, -7, math.pi / 2), opts.blanket)
	paintCan(ctx, -8.6, 0.6, -2.6, opts.accent)
	yard(ctx, opts, 0, -3.5, 3.5)
end

local function twoStorey(ctx: Ctx, opts: Options)
	local b = ctx.base
	local MID = 11.6 -- upstairs floor top
	local TOP = 20.6
	blk(ctx.model, "Floor", b, -10, 10, 0, 0.6, -21, -1, FLOOR)
	-- Ground floor walls.
	wallRun(ctx, true, -11, 11, -1, 0, 0, MID, { door(1, 8), win(-8, -4, 3.6, 7.6) })
	wallRun(ctx, true, -11, 11, -22, -21, 0, MID, { win(-1, 3, 4.6, 7.6) })
	wallRun(ctx, false, -21, -1, -11, -10, 0, MID, {})
	wallRun(ctx, false, -21, -1, 10, 11, 0, MID, { win(-17, -13, 3.6, 7.6) })
	-- Upstairs walls.
	wallRun(ctx, true, -11, 11, -1, 0, MID, TOP, { win(-7, -3, 14.6, 18.6), win(3, 7, 14.6, 18.6) })
	wallRun(ctx, true, -11, 11, -22, -21, MID, TOP, { win(-2, 2, 14.6, 18.6) })
	wallRun(ctx, false, -21, -1, -11, -10, MID, TOP, { win(-14, -8, 14.6, 18.6) })
	wallRun(ctx, false, -21, -1, 10, 11, MID, TOP, { win(-14, -8, 14.6, 18.6) })
	-- Upstairs floor with a hole over the stairs (x -10..-6, z -21..-4.4).
	blk(ctx.model, "UpstairsFloor", b, -6, 10, MID - 1, MID, -21, -1, FLOOR)
	blk(ctx.model, "UpstairsFloor", b, -10, -6, MID - 1, MID, -4.4, -1, FLOOR)
	blk(ctx.model, "StairRail", b, -6, -5.7, MID, MID + 2.8, -21, -6.6, C.White)
	-- Stairs: 11 solid steps, 1 stud up and 1.5 studs along each, climbing
	-- from the back wall toward the front.
	local stairs = CityParts.model(ctx.model, "Stairs")
	for i = 1, 11 do
		local z0 = -20.9 + (i - 1) * 1.5
		blk(stairs, "Step", b, -10, -6, 0.6, 0.6 + i, z0, z0 + 1.5, C.Wood)
	end
	-- Side-gable roof, ridge along Z.
	local rs = Vector3.new(24, 5, 12)
	wedge(ctx.model, "Roof", rs, b * CFrame.new(-6, TOP + 2.5, -11) * CFrame.Angles(0, math.pi / 2, 0), opts.roof)
	wedge(ctx.model, "Roof", rs, b * CFrame.new(6, TOP + 2.5, -11) * CFrame.Angles(0, -math.pi / 2, 0), opts.roof)
	-- Ground floor: living room on the right, kitchen at the back.
	tv(ctx, spot(ctx, 9.1, 0.6, -9, math.pi / 2), opts.tvScene or 2)
	rug(ctx, spot(ctx, 6.3, 0.6, -9, 0), 4.5, 6, opts.accent)
	couch(ctx, spot(ctx, 3, 0.6, -9, -math.pi / 2), opts.couch)
	kitchen(ctx, spot(ctx, -1.2, 0.6, -19.85, math.pi), spot(ctx, 3.4, 0.6, -19.7, math.pi))
	paintCan(ctx, 9.1, 0.6, -2.6, opts.accent)
	-- Upstairs bedroom.
	bed(ctx, spot(ctx, 5, MID, -17.3, math.pi), opts.blanket)
	rug(ctx, spot(ctx, 2, MID, -10, 0), 6, 4.5, opts.accent)
	blk(ctx.model, "Desk", b, 5.5, 9.9, MID, MID + 2.8, -4, -1.1, C.Wood)
	blk(ctx.model, "Bookshelf", b, 9.2, 9.9, MID, MID + 5.4, -12.5, -8.8, opts.accent)
	yard(ctx, opts, 4.5, 1, 8)
end

local function modern(ctx: Ctx, opts: Options)
	local b = ctx.base
	local H = 13
	blk(ctx.model, "Floor", b, -11, 11, 0, 0.6, -19, -1, FLOOR)
	wallRun(ctx, true, -12, 12, -1, 0, 0, H, { door(-9, -2), win(1, 10, 2.6, 10.6) })
	wallRun(ctx, true, -12, 12, -20, -19, 0, H, { win(-3, 3, 4.6, 9.6) })
	wallRun(ctx, false, -19, -1, -12, -11, 0, H, { win(-14, -6, 3.6, 9.6) })
	wallRun(ctx, false, -19, -1, 11, 12, 0, H, { win(-15, -12, 4.6, 9.6) })
	-- Flat roof with a deep overhang and a coloured fascia band.
	blk(ctx.model, "Roof", b, -14, 14, H, H + 1, -22, 2, opts.roof)
	blk(ctx.model, "RoofTrim", b, -14, 14, H + 0.1, H + 0.9, 2, 2.3, opts.accent, TRIM)
	blk(ctx.model, "AccentFin", b, -12.6, -12, 0, H, -0.8, 0.4, opts.accent)
	-- Inside.
	tv(ctx, spot(ctx, -7, 0.6, -18.2, math.pi), opts.tvScene or 3)
	rug(ctx, spot(ctx, -7, 0.6, -13.6, 0), 6, 5, opts.accent)
	couch(ctx, spot(ctx, -7, 0.6, -9.2, 0), opts.couch)
	kitchen(ctx, spot(ctx, 5.3, 0.6, -17.85, math.pi), spot(ctx, 9.6, 0.6, -17.7, math.pi))
	bed(ctx, spot(ctx, 7.3, 0.6, -7, math.pi / 2), opts.blanket)
	paintCan(ctx, -10.1, 0.6, -2.6, opts.accent)
	yard(ctx, opts, -5.5, -9, -2)
end

local BUILDERS: { [string]: (Ctx, Options) -> () } = {
	Cottage = cottage,
	TwoStorey = twoStorey,
	Modern = modern,
}

-- Builds one house under `parent`. `base` is the front-wall frame (see top).
function HouseKit.build(parent: Instance, base: CFrame, opts: Options): Model
	local model = CityParts.model(parent, string.format("House%d", opts.id))
	model:SetAttribute("HouseId", opts.id)
	model:SetAttribute("Design", opts.design)
	model:SetAttribute("DefaultPaint", opts.paint)
	model:SetAttribute("PaintIndex", opts.paint)
	model:SetAttribute("OwnerUserId", 0)
	local ctx: Ctx = {
		model = model,
		base = base,
		wallColor = HouseKit.PALETTE[opts.paint],
	}
	BUILDERS[opts.design](ctx, opts)
	return model
end

return HouseKit
