--[[
	Scenes: Hero series Part 1 "One Cheer", the ROBLOX shots
	---------------------------------------------------------
	One entry per scene, in story order. Keys: 1-9 and 0 play scenes 1-10,
	Shift+1..9 play scenes 11-19 (see FilmDirector). Every scene starts and
	ends with about 1 s of handle.

	Source: studio/scripts/2026-12-20/series_hero/production_part1.md (section 3).
	AI shots (lines 1, 5, 10, 15, 16, 17, 20, 21, 22, 23, 25, 27) are not
	recorded here; P05 and the Ferris set piece only give start frames /
	references for some of them.

	Positions come from Layout (anchors) plus offsets, so the scenes follow the
	map if Layout moves. All framing keeps the subjects in the centre third,
	because the final video is a 9:16 crop of the 16:9 recording.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Layout = require(ReplicatedStorage:WaitForChild("Shared"):WaitForChild("Layout"))
local Actors = require(script.Parent.Actors)
local FilmConfig = require(script.Parent.FilmConfig)
local Props = require(script.Parent.Props)
local ScenePlayer = require(script.Parent.ScenePlayer)

local V = Vector3.new
local F = Layout.FLOOR_Y

---------------------------------------------------------------------------
-- Anchors (Layout positions plus offsets)
---------------------------------------------------------------------------

local FC = Layout.Ferris.center -- (-112, 36, -45)
local WHEEL_R = Layout.Ferris.radius
local HANG = CFrame.new(FC + V(0, WHEEL_R, 0)) -- hinge of the top cart (wheel held still)
local TIP = 35 -- degrees the broken cart tips

local A = {
	bingo = Layout.DanceStage.center, -- the reserved free spot in the plaza: the bingo tent goes here
	screen = Layout.Screen.position,
	crosswalk = V(0, 0, Layout.Road.z),
	gate = V(FC.X + 34, 0, FC.Z - 1), -- on the gravel path to the wheel
	wheelBase = V(FC.X, 0, FC.Z + 16), -- open grass south of the wheel platform
	candy = V(FC.X + 26, 0, FC.Z + 15), -- cotton candy stand (scene-only)
	fallenCart = V(FC.X - 16, 0, FC.Z + 17), -- west of the crowd area
	plazaNorth = V(0, F, -20), -- open paving between the fountain and the stands
}

-- A point on a spoke of the held-still wheel (deg = spoke angle, r = distance from the hub).
local function spoke(deg: number, r: number, dz: number?): Vector3
	local a = math.rad(deg)
	return FC + V(math.cos(a) * r, math.sin(a) * r, dz or 0)
end

local GLOOM_ON_FRAME = spoke(63, 16, 2.9) -- just in front of the near spoke (z = FC.Z + 1.8)
local MAX_ABOVE = HANG.Position + V(2.6, 5.8, 4.2)
local MAX_POINTING = V(FC.X + 12, 58, FC.Z + 8)

---------------------------------------------------------------------------
-- Helpers used by several scenes
---------------------------------------------------------------------------

-- The scene copy of the top cart, tipped `angle` degrees, swaying gently.
local function addCart(ctx, angle: number, sway: number?)
	local cart = Props.ferrisCart(ctx.folder, HANG)
	cart:setAngle(angle)
	ctx.carts.top = cart
	if angle ~= 0 then
		cart.crack.Transparency = 0
	end
	if sway and sway > 0 then
		ctx:every(function(t)
			cart:setAngle(angle + math.sin(t * 1.4) * sway)
			return nil
		end)
	end
	return cart
end

local function barPoint(ctx): Vector3
	local cart = ctx.carts.top
	return if cart then cart.bar.Position else HANG.Position + V(1.2, -5.3, 0)
end

-- Kai's root when hanging by his left hand from the bar (cart tipped TIP degrees).
local function kaiHangCF(ctx): CFrame
	local s = 0.85
	local grip = barPoint(ctx)
	local pos = grip - V(1.5 * s, 1.9 * s, 0)
	return CFrame.lookAt(pos, pos + V(0, 0, 1))
end

local function hangKai(ctx, blend: number?)
	local kai = ctx.actors.kai
	if kai then
		ScenePlayer.ACTIONS.hang(ctx, kai, {
			from = function(c)
				return barPoint(c)
			end,
			arm = "L",
			blend = blend,
		})
	end
end

-- Keeps a prop model on an actor's body part every frame.
local function holdProp(ctx, model: Model, actorId: string, partName: string, offset: CFrame)
	ctx:every(function()
		local actor = ctx.actors[actorId]
		local part = actor and Actors.part(actor, partName)
		if part and model.Parent then
			model:PivotTo(part.CFrame * offset)
		end
		return model.Parent == nil
	end)
end

-- A foam finger held in a raised hand: palm at the hand, finger along the arm.
local function inHand(scale: number): CFrame
	return CFrame.new(0, -1.55 * scale, 0) * CFrame.Angles(math.pi, 0, 0)
end

-- Kai's foam finger falls from his right hand and the catcher catches it.
local function dropFinger(ctx, catcherId: string, fallTime: number)
	local kai = ctx.actors.kai
	local catcher = ctx.actors[catcherId]
	if not (kai and catcher) then
		return
	end
	local arm = Actors.part(kai, "Right Arm")
	if not arm then
		return
	end
	Actors.setFinger(kai, false)
	local start = arm.CFrame * CFrame.new(0, -1.5 * kai.scale, 0)
	local prop = Props.foamFinger(ctx.folder, start)
	ctx.props.finger = prop
	local t0 = ctx.t
	ctx:every(function(t)
		local cArm = Actors.part(catcher, "Right Arm")
		if not cArm then
			return true
		end
		local catchCF = cArm.CFrame * inHand(catcher.scale)
		local a = math.clamp((t - t0) / fallTime, 0, 1)
		if a < 1 then
			local p0, p1 = start.Position, catchCF.Position
			local flat = p0:Lerp(p1, a)
			local y = p0.Y + (p1.Y - p0.Y) * a * a -- speeds up as it falls
			prop:PivotTo(CFrame.new(flat.X, y, flat.Z) * CFrame.Angles(a * 7, a * 2.5, a * 1.5))
		else
			prop:PivotTo(catchCF)
		end
		return nil
	end)
end

-- Gray boo puffs drifting up from below toward a target, every `gap` seconds.
local function puffStream(ctx, fromT: number, toT: number, gap: number, target: () -> Vector3, spread: number)
	local nextT = fromT
	ctx:every(function(t)
		if t >= toT then
			return true
		end
		if t >= nextT then
			nextT += gap
			local goal = target()
			local start = goal + V(ctx.rng:NextNumber(-spread, spread), -ctx.rng:NextNumber(5, 9), 3)
			Props.booPuff(ctx.folder, start, (goal - start) * 0.8)
		end
		return nil
	end)
end

local function counterSpin(ctx, actorId: string, fromT: number, toT: number, from: number, to: number)
	ctx:every(function(t)
		local actor = ctx.actors[actorId]
		if not actor or t < fromT then
			return nil
		end
		local a = math.clamp((t - fromT) / (toT - fromT), 0, 1)
		Actors.setCounter(actor, from + (to - from) * a)
		return a >= 1
	end)
end

local function head(id: string)
	return { actor = id, part = "Head" }
end
local function torso(id: string)
	return { actor = id, part = "Torso" }
end

-- Glove macro camera: in the counter screen's own space (its +X face shows the digits).
local function gloveCam(dist: number, up: number, side: number)
	return { actor = "max", part = "GloveCounter", ["local"] = CFrame.new(dist, up, side) }
end
local GLOVE_LOOK = { actor = "max", part = "GloveCounter", ["local"] = CFrame.new(0, 0.19, -0.17) }

---------------------------------------------------------------------------
-- The scenes
---------------------------------------------------------------------------

local Scenes = {}

Scenes.list = {
	-------------------------------------------------------------------- 1
	{
		id = "R02",
		lines = { 2 },
		title = "Max checks his glove, then dives to the kid under the sign",
		duration = 6,
		setup = function(ctx)
			local kid = A.bingo + V(-10, 0, 12)
			local base = kid + V(0, 0, 5.2)
			local g = ctx:ground(base.X, base.Z)
			local cf = CFrame.lookAt(V(base.X, g, base.Z), V(kid.X, g, kid.Z))
			ctx.props.sign = Props.fairSign(ctx.folder, cf, true)
			local tentCF =
				CFrame.lookAt(V(A.bingo.X, ctx:ground(A.bingo.X, A.bingo.Z), A.bingo.Z), V(A.bingo.X, 0, A.bingo.Z + 1))
			ctx.props.tent = Props.bingoTent(ctx.folder, tentCF)
		end,
		actors = {
			{
				id = "kid",
				template = "ExtraK3",
				at = A.bingo + V(-10, 0, 12),
				face = A.bingo + V(-10, 0, 40),
				sit = true,
				expr = "shocked",
			},
			{
				id = "max",
				template = "MaxShine",
				at = A.bingo + V(-9, 0, 8),
				air = 10.5,
				face = A.bingo + V(-9, 0, 40),
				pose = "hover",
				bob = 0.18,
			},
		},
		crowds = {
			{
				group = "c",
				count = 5,
				center = A.bingo + V(-1, 0, 11),
				size = Vector2.new(7, 2),
				face = A.bingo + V(-10, 0, 14),
				seed = 3,
			},
		},
		actions = {
			{ t = 0.2, a = "kid", act = "wave" },
			{ t = 0.3, a = "c*", act = "point", pose = "point", jitter = 0.6 },
			{ t = 0.4, a = "c*", act = "shake", jitter = 0.4 },
			{ t = 1.0, a = "max", act = "pose", pose = "glove", dur = 0.5, keep = true },
			{ t = 1.8, a = "kid", act = "wave" },
			{ t = 3.3, a = "max", act = "pose", pose = "fly", dur = 0.25 },
			{
				t = 3.35,
				a = "max",
				act = "move",
				to = A.bingo + V(-10, 4.6, 14.4),
				dur = 0.8,
				ease = "in",
				lean = 55,
				face = A.bingo + V(-10, 0, 16),
			},
			{ t = 4.2, a = "max", act = "pose", pose = "carry", dur = 0.3 },
			{ t = 4.2, a = "kid", act = "expr", face = "smile" },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.bingo + V(-9.5, 6, 29), look = A.bingo + V(-9.5, 6.5, 10), fov = 45 },
					{ t = 1.0, pos = A.bingo + V(-9.5, 6, 29), look = A.bingo + V(-9.5, 6.5, 10), fov = 45 },
					{
						t = 3.1,
						pos = A.bingo + V(-9.1, 10.2, 14.5),
						look = { actor = "max", part = "Glove" },
						fov = 34,
					},
					{
						t = 3.35,
						pos = A.bingo + V(-9.1, 10.2, 14.5),
						look = { actor = "max", part = "Glove" },
						fov = 34,
					},
					{
						t = 4.4,
						pos = A.bingo + V(-9.6, 7.5, 24),
						look = { mix = { torso("max"), head("kid") } },
						fov = 45,
					},
					{
						t = 6,
						pos = A.bingo + V(-9.6, 7.2, 23.5),
						look = { mix = { torso("max"), head("kid") } },
						fov = 45,
					},
				},
			},
		},
	},
	-------------------------------------------------------------------- 2
	{
		id = "R03",
		lines = { 3 },
		title = "Cheered jogger sparkles gold; booed man drains gray",
		duration = 7,
		actors = {
			{ id = "jog", template = "Jogger", at = A.plazaNorth + V(-2, 0, -24), face = A.plazaNorth + V(-2, 0, 10) },
			{
				id = "man",
				template = "BooedMan",
				at = A.plazaNorth + V(3.5, 0, -10),
				face = A.plazaNorth + V(3.5, 0, 20),
			},
		},
		crowds = {
			{
				group = "ch",
				count = 6,
				center = A.plazaNorth + V(-8, 0, -6),
				size = Vector2.new(4, 12),
				face = A.plazaNorth + V(-2, 0, -6),
				seed = 5,
			},
			{
				group = "bo",
				count = 6,
				center = A.plazaNorth + V(9.5, 0, -9),
				size = Vector2.new(4, 10),
				face = A.plazaNorth + V(3.5, 0, -10),
				seed = 6,
			},
		},
		actions = {
			{ t = 0.6, a = "jog", act = "run", to = A.plazaNorth + V(-1.5, 0, 0), speed = 7 },
			{ t = 0.8, a = "ch*", act = "cheer", jitter = 0.4 },
			{ t = 0.9, a = { "ch1", "ch3", "ch5" }, act = "point", pose = "point" },
			{ t = 1.2, a = "jog", act = "sparkle", dur = 5, rate = 40 },
			{ t = 0.8, a = "bo*", act = "boo", puffs = 3, every = 0.8, toward = head("man"), jitter = 0.4 },
			{ t = 1.0, a = { "bo2", "bo4" }, act = "point", pose = "point" },
			{ t = 1.0, a = "man", act = "expr", face = "shocked" },
			{ t = 1.2, a = "man", act = "gray", level = 1, dur = 2.0 },
			{ t = 2.6, a = "jog", act = "run", to = A.plazaNorth + V(-1.5, 0, 3), speed = 11 },
			{ t = 3.4, a = "man", act = "pose", pose = "headDown", dur = 0.6 },
			{ t = 3.4, a = "man", act = "expr", face = "flat" },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.plazaNorth + V(0, 30, 24), look = A.plazaNorth + V(0, 2, -6), fov = 60 },
					{ t = 6, pos = A.plazaNorth + V(0, 8, 10), look = A.plazaNorth + V(0, 3.5, -5), fov = 55 },
					{ t = 7, pos = A.plazaNorth + V(0, 7.8, 9.6), look = A.plazaNorth + V(0, 3.5, -5), fov = 55 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 3
	{
		id = "R04",
		lines = { 4 },
		title = "Grandpa floats up out of the bingo tent with his card",
		duration = 6,
		setup = function(ctx)
			local g = ctx:ground(A.bingo.X, A.bingo.Z)
			local cf = CFrame.lookAt(V(A.bingo.X, g, A.bingo.Z), V(A.bingo.X, g, A.bingo.Z + 1))
			ctx.props.tent = Props.bingoTent(ctx.folder, cf)
		end,
		actors = {
			{
				id = "gp",
				template = "Grandpa",
				at = A.bingo + V(0, 0, 4.5),
				face = A.bingo + V(0, 0, 30),
				pose = "holdCard",
			},
		},
		crowds = {
			{
				group = "in",
				count = 6,
				center = A.bingo + V(0, 0, 0.8),
				size = Vector2.new(10, 0.5),
				face = A.bingo + V(0, 0, 20),
				seed = 8,
			},
			{
				group = "fr",
				count = 4,
				center = A.bingo + V(0, 0, 8.5),
				size = Vector2.new(13, 1),
				face = A.bingo + V(0, 0, 4),
				seed = 9,
			},
		},
		ready = function(ctx)
			local gp = ctx.actors.gp
			local t = gp and Actors.part(gp, "Torso")
			if t then
				local card = Props.bingoCard(ctx.folder, t.CFrame * CFrame.new(0, 2.7, -1.1))
				holdProp(ctx, card, "gp", "Torso", CFrame.new(0, 2.7, -1.1) * CFrame.Angles(math.rad(-15), 0, 0))
			end
		end,
		actions = {
			{ t = 0.4, a = "in*", act = "cheer", jitter = 0.3 },
			{ t = 0.5, a = "fr*", act = "celebrate", hops = 4, sparkle = false, jitter = 0.4 },
			{ t = 1.0, a = "gp", act = "move", to = A.bingo + V(0, 12.4, 4.5), dur = 3.8, ease = "out" },
			{ t = 1.0, a = "gp", act = "float", amp = 0.3, freq = 0.7 },
			{ t = 1.2, a = "gp", act = "sparkle", dur = 4.5, rate = 20 },
			{ t = 1.2, a = "in*", act = "jump", jitter = 0.3 },
			{ t = 2.2, a = "in*", act = "jump", jitter = 0.3 },
			{ t = 2.4, a = "in*", act = "lookUp", deg = 40, jitter = 0.3 },
			{ t = 3.2, a = "in*", act = "jump", jitter = 0.3 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.bingo + V(0, 1.3, 21.5), look = A.bingo + V(0, 5, 4), fov = 55 },
					{ t = 1.0, pos = A.bingo + V(0, 1.3, 21.5), look = A.bingo + V(0, 5, 4), fov = 55 },
					{ t = 4.9, pos = A.bingo + V(0, 1.6, 21), look = head("gp"), fov = 55 },
					{ t = 6, pos = A.bingo + V(0, 1.6, 21), look = head("gp"), fov = 55 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 4
	{
		id = "P05",
		lines = { 5 },
		title = "Start-frame plate for AI line 5: crossing guard, truck stops, kids cross",
		plate = true,
		duration = 5,
		setup = function(ctx)
			local lane = A.crosswalk + V(40, 0, -3)
			local g = ctx:ground(lane.X, lane.Z)
			local cf = CFrame.lookAt(V(lane.X, g, lane.Z), V(lane.X - 1, g, lane.Z))
			local truck = Props.truck(ctx.folder, cf)
			ctx.props.truck = truck
			local stopX = A.crosswalk.X + 9.3
			ctx:every(function(t)
				local a = math.clamp((t - 0.2) / 2.8, 0, 1)
				local e = TweenService:GetValue(a, Enum.EasingStyle.Quad, Enum.EasingDirection.Out)
				local x = lane.X + (stopX - lane.X) * e
				truck:PivotTo(CFrame.lookAt(V(x, g, lane.Z), V(x - 1, g, lane.Z)))
				return nil
			end)
		end,
		actors = {
			{
				id = "guard",
				template = "CrossingGuard",
				at = A.crosswalk + V(0, 0, -1.5),
				face = A.crosswalk + V(30, 0, -1.5),
				expr = "determined",
			},
			{
				id = "k1",
				template = "ExtraK2",
				at = A.crosswalk + V(-2.5, 0, -9.2),
				face = A.crosswalk + V(-2.5, 0, 20),
			},
			{
				id = "k2",
				template = "ExtraK5",
				at = A.crosswalk + V(-3.4, 0, -11),
				face = A.crosswalk + V(-3.4, 0, 20),
			},
			{
				id = "k3",
				template = "ExtraK7",
				at = A.crosswalk + V(-1.6, 0, -12.5),
				face = A.crosswalk + V(-1.6, 0, 20),
			},
			{ id = "driver", template = "ExtraA4", at = A.crosswalk + V(40, 0, -3), face = A.crosswalk + V(0, 0, -3) },
		},
		ready = function(ctx)
			local driver = ctx.actors.driver
			if driver then
				Actors.setPose(driver, "sit", 0)
				driver.follow = function()
					return ctx.props.truck:GetPivot() * CFrame.new(-1.0, 2.4, -3.2)
				end
			end
		end,
		actions = {
			{ t = 0.3, a = "guard", act = "pose", pose = "stopHand", dur = 0.4 },
			{ t = 0.3, a = "k1", act = "walk", to = A.crosswalk + V(-2.5, 0, 9), speed = 4.5 },
			{ t = 0.6, a = "k2", act = "walk", to = A.crosswalk + V(-3.4, 0, 8), speed = 4.5 },
			{ t = 0.9, a = "k3", act = "walk", to = A.crosswalk + V(-1.6, 0, 7), speed = 4.5 },
			{
				t = 3.0,
				run = function(ctx)
					ctx:impact(0.12, 0.3)
				end,
			},
			{ t = 3.0, a = "driver", act = "jump", height = 0.5, dur = 0.35 },
			{ t = 3.0, a = "driver", act = "expr", face = "shocked" },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.crosswalk + V(1.5, 4.4, -16.5), look = A.crosswalk + V(2.5, 3.2, -2), fov = 50 },
					{ t = 5, pos = A.crosswalk + V(1.2, 4.2, -15), look = A.crosswalk + V(2.5, 3.2, -2), fov = 50 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 5
	{
		id = "R06",
		lines = { 6 },
		title = "Movie night: the audience turns and boos the spoiler kid gray",
		duration = 6,
		setup = function(ctx)
			ctx.props.sky = Props.skyPanel(ctx.folder, A.screen, Layout.Screen.size)
			for _, z in { -46, -50, -54 } do
				local g = ctx:ground(0, A.plazaNorth.Z + z + 20)
				Props.benchRow(ctx.folder, CFrame.new(0, g, A.plazaNorth.Z + z + 20), 18)
			end
		end,
		actors = {
			{
				id = "kid",
				template = "SpoilerKid",
				at = A.plazaNorth + V(0, 0, -26.2),
				air = F + 1.8 + 2.4,
				face = A.screen,
				pose = "phoneUp",
				expr = "smug",
			},
		},
		crowds = {
			{
				group = "au",
				count = 6,
				center = A.plazaNorth + V(0, 0, -30.2),
				size = Vector2.new(16, 0),
				face = A.screen,
				seat = F + 1.8,
				seed = 12,
			},
			{
				group = "av",
				count = 6,
				center = A.plazaNorth + V(0, 0, -34.2),
				size = Vector2.new(16, 0),
				face = A.screen,
				seat = F + 1.8,
				seed = 13,
			},
		},
		actions = {
			{ t = 0.6, a = { "au*", "av*" }, act = "face", to = head("kid"), dur = 0.5, jitter = 0.5 },
			{ t = 1.0, a = "kid", act = "expr", face = "shocked" },
			{ t = 1.2, a = { "au*", "av*" }, act = "boo", puffs = 2, every = 0.9, toward = head("kid"), jitter = 0.5 },
			{ t = 1.4, a = "kid", act = "gray", level = 1, dur = 1.8 },
			{ t = 2.0, a = "kid", act = "shake", body = true, amp = 0.04, dur = 1.4, armAmp = 3 },
			{ t = 3.6, a = "kid", act = "pose", pose = "headDown", dur = 0.6, keep = true },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.plazaNorth + V(0.5, 7.5, -43), look = A.plazaNorth + V(0, 5.2, -26.5), fov = 45 },
					{
						t = 6,
						pos = A.plazaNorth + V(0.3, 7.2, -40.5),
						look = A.plazaNorth + V(0, 5.2, -26.5),
						fov = 45,
					},
				},
			},
		},
	},
	-------------------------------------------------------------------- 6
	{
		id = "R07",
		lines = { 7 },
		title = "Kai yells with the foam finger up; Max flies over in gold",
		duration = 6,
		actors = {
			{
				id = "kai",
				template = "Kai",
				at = A.plazaNorth + V(-2, 0, 0),
				face = A.plazaNorth + V(-2, 0, 20),
				pose = "fingerUp",
			},
			{
				id = "max",
				template = "MaxShine",
				at = A.plazaNorth + V(-36, 0, -12),
				air = 19,
				face = A.plazaNorth + V(40, 0, -12),
				pose = "fly",
			},
		},
		crowds = {
			{
				group = "f",
				count = 4,
				center = A.plazaNorth + V(-2, 0, -8),
				size = Vector2.new(16, 3),
				face = A.plazaNorth + V(-2, 0, 10),
				seed = 14,
			},
		},
		ready = function(ctx)
			local max = ctx.actors.max
			if max then
				max.cf = max.cf * CFrame.Angles(math.rad(-70), 0, 0)
			end
		end,
		actions = {
			{ t = 0.6, a = "kai", act = "expr", face = "shout" },
			{ t = 0.6, a = "f*", act = "cheer", jitter = 0.5 },
			{ t = 1.0, a = "kai", act = "jump", height = 1.4 },
			{ t = 1.4, a = "max", act = "move", to = A.plazaNorth + V(34, 21, -12), dur = 3.2, ease = "linear" },
			{ t = 1.4, a = "max", act = "sparkle", dur = 3.4, rate = 25 },
			{ t = 1.6, a = "kai", act = "lookUp", deg = 40 },
			{ t = 2.4, a = "kai", act = "jump", height = 1.4 },
			{ t = 3.4, a = "kai", act = "look", pitch = -40, deg = -30 },
			{ t = 3.6, a = "f*", act = "lookUp", deg = 35, jitter = 0.3 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.plazaNorth + V(-2, 1.0, 7.5), look = head("kai"), fov = 55 },
					{ t = 1.6, pos = A.plazaNorth + V(-2, 1.0, 7.5), look = head("kai"), fov = 55 },
					{
						t = 3.0,
						pos = A.plazaNorth + V(-2, 0.9, 7.8),
						look = { mix = { head("kai"), torso("max") }, w = 0.7 },
						fov = 58,
					},
					{
						t = 4.4,
						pos = A.plazaNorth + V(-2, 0.9, 7.8),
						look = { mix = { head("kai"), torso("max") }, w = 0.8 },
						fov = 58,
					},
					{
						t = 6,
						pos = A.plazaNorth + V(-2, 0.9, 7.8),
						look = { mix = { head("kai"), torso("max") }, w = 0.6 },
						fov = 58,
					},
				},
			},
		},
	},
	-------------------------------------------------------------------- 7
	{
		id = "R08",
		lines = { 8 },
		title = "Kai boos Gloom the loudest as Gloom walks past a fallen sign",
		duration = 6,
		setup = function(ctx)
			local p = A.plazaNorth + V(9, 0, -7)
			local g = ctx:ground(p.X, p.Z)
			ctx.props.sign = Props.fairSign(ctx.folder, CFrame.lookAt(V(p.X, g, p.Z), V(p.X + 1, g, p.Z - 6)), true)
		end,
		actors = {
			{ id = "kai", template = "Kai", at = A.plazaNorth + V(14, 0, 10), face = A.plazaNorth + V(12, 0, -2) },
			{
				id = "gloom",
				template = "Gloom",
				at = A.plazaNorth + V(-2, 0, -4),
				face = A.plazaNorth + V(30, 0, -4),
				pose = "headDown",
			},
			{ id = "f1", template = "ExtraA2", at = A.plazaNorth + V(11, 0, 5.5), face = A.plazaNorth + V(12, 0, -4) },
			{ id = "f2", template = "ExtraK6", at = A.plazaNorth + V(17.5, 0, 5), face = A.plazaNorth + V(14, 0, -4) },
		},
		actions = {
			{ t = 0.3, a = "gloom", act = "walk", to = A.plazaNorth + V(26, 0, -4), speed = 5 },
			{ t = 0.3, a = "gloom", act = "expr", face = "flat" },
			{ t = 0.8, a = "kai", act = "boo", puffs = 4, every = 0.7, toward = head("gloom"), dur = 3.5 },
			{ t = 1.3, a = { "f1", "f2" }, act = "boo", puffs = 1, toward = head("gloom"), dur = 1.5, jitter = 0.6 },
			{ t = 1.4, a = "kai", act = "jump", height = 0.8, dur = 0.4 },
			{ t = 2.8, a = "kai", act = "jump", height = 0.8, dur = 0.4 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.plazaNorth + V(16.2, 5.4, 16.5), look = A.plazaNorth + V(13, 4, -2), fov = 50 },
					{
						t = 6,
						pos = A.plazaNorth + V(15.8, 5.3, 15.5),
						look = { mix = { A.plazaNorth + V(13, 4, -2), head("gloom") }, w = 0.35 },
						fov = 50,
					},
				},
			},
		},
	},
	-------------------------------------------------------------------- 8
	{
		id = "R09",
		lines = { 9 },
		title = "Kai walks through the balloon gate, the Ferris wheel turning behind",
		duration = 6,
		setup = function(ctx)
			local g = ctx:ground(A.gate.X, A.gate.Z)
			ctx.props.arch =
				Props.balloonArch(ctx.folder, CFrame.new(A.gate.X, g, A.gate.Z) * CFrame.Angles(0, math.rad(90), 0), 10)
		end,
		actors = {
			{
				id = "kai",
				template = "Kai",
				at = A.gate + V(-12, 0, 0),
				face = A.gate + V(20, 0, 0),
				pose = "fingerUp",
			},
		},
		crowds = {
			{
				group = "fg",
				count = 6,
				center = A.gate + V(-24, 0, 12),
				size = Vector2.new(10, 5),
				face = FC + V(0, -36, 0),
				seed = 15,
			},
		},
		actions = {
			{ t = 0.3, a = "kai", act = "expr", face = "smile" },
			{ t = 0.6, a = "kai", act = "walk", to = A.gate + V(8, 0, 0), speed = 5 },
			{ t = 0.6, a = "fg*", act = "lookUp", deg = 30, jitter = 0.5 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.gate + V(-3, 4, 0.5), look = A.gate + V(-12, 8, 0), fov = 50 },
					{ t = 0.6, pos = A.gate + V(-3, 4, 0.5), look = A.gate + V(-12, 8, 0), fov = 50 },
					{ t = 4.6, pos = A.gate + V(17, 4, 0.5), look = A.gate + V(8, 8, 0), fov = 50, ease = "linear" },
					{ t = 6, pos = A.gate + V(17.6, 4, 0.5), look = A.gate + V(8, 8, 0), fov = 50 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 9
	{
		id = "SET",
		lines = { 10, 20, 21, 22, 23 },
		title = "Ferris set piece: click, tip, finger falls, Gloom climbs, one spark, leap into the cotton candy",
		plate = true,
		wheel = true,
		duration = 15,
		setup = function(ctx)
			addCart(ctx, 0)
			local g = ctx:ground(A.candy.X, A.candy.Z)
			ctx.props.stand = Props.cottonCandyStand(
				ctx.folder,
				CFrame.lookAt(V(A.candy.X, g, A.candy.Z), V(A.candy.X, g, A.candy.Z + 1))
			)
		end,
		actors = {
			{
				id = "kai",
				template = "Kai",
				cf = function()
					local pos = HANG.Position + V(0, -6.7 + 3 * 0.85, 0)
					return CFrame.lookAt(pos, pos + V(0, 0, 1))
				end,
				pose = "fingerUp",
			},
			{
				id = "gloom",
				template = "Gloom",
				cf = function()
					local pos = spoke(63, 12, 2.9)
					return CFrame.lookAt(pos, pos + V(0, 0, -1))
				end,
				base = "climb",
			},
			{
				id = "max",
				template = "MaxShine",
				at = MAX_ABOVE,
				air = MAX_ABOVE.Y,
				face = A.wheelBase,
				pose = "crossArms",
				bob = 0.2,
				expr = "smug",
			},
			{ id = "girl", template = "HeadbandGirl", at = A.wheelBase + V(0.5, 0, -3.5), face = FC },
		},
		crowds = {
			{
				group = "cw",
				count = 12,
				center = A.wheelBase + V(0, 0, 2),
				size = Vector2.new(16, 5),
				face = FC,
				seed = 21,
			},
		},
		ready = function(ctx)
			local kai = ctx.actors.kai
			local cart = ctx.carts.top
			if kai and cart then
				local rel = HANG:Inverse() * kai.cf
				kai.follow = function()
					return cart.model:GetPivot() * rel
				end
			end
		end,
		actions = {
			{ t = 0.1, a = "kai", act = "expr", face = "smile" },
			{
				t = 0.1,
				run = function(ctx)
					local kai = ctx.actors.kai
					if kai then
						Actors.oscillate(kai, "RS", "x", 16, 2, 1.4)
					end
				end,
			},
			{ t = 0.2, a = "cw*", act = "lookUp", deg = 35, jitter = 0.5 },
			-- The tiny click: the hinge jolts and cracks.
			{
				t = 1.5,
				run = function(ctx)
					local cart = ctx.carts.top
					cart.crack.Transparency = 0
					local t0 = ctx.t
					ctx:every(function(t)
						local a = (t - t0) / 0.3
						if a >= 1 then
							cart:setAngle(0)
							return true
						end
						cart:setAngle(math.sin(a * math.pi * 3) * 3 * (1 - a))
						return nil
					end)
					ctx:impact(0.06, 0.2)
				end,
			},
			{ t = 1.6, a = "kai", act = "expr", face = "shocked" },
			-- The cart tips (0 -> 35 deg in 0.4 s), then swings.
			{
				t = 2.0,
				run = function(ctx)
					local cart = ctx.carts.top
					local t0 = ctx.t
					ctx.props.tipping = true
					ctx:every(function(t)
						if not ctx.props.tipping then
							return true
						end
						local dt = t - t0
						local angle
						if dt < 0.4 then
							angle = TIP
								* TweenService:GetValue(dt / 0.4, Enum.EasingStyle.Back, Enum.EasingDirection.Out)
						else
							angle = TIP + 8 * math.exp(-(dt - 0.4) * 0.7) * math.sin((dt - 0.4) * 4)
						end
						cart:setAngle(angle)
						return nil
					end)
					ctx:impact(0.35, 0.45)
				end,
			},
			{
				t = 2.3,
				run = function(ctx)
					hangKai(ctx, 0.3)
					dropFinger(ctx, "girl", 1.6)
				end,
			},
			{ t = 2.6, a = { "cw1", "cw4", "cw7" }, act = "point", pose = "point" },
			{ t = 2.6, a = "cw*", act = "expr", face = "shocked" },
			{ t = 3.2, a = "girl", act = "pose", pose = "reachUp", dur = 0.4 },
			{ t = 3.2, a = "girl", act = "walk", to = A.wheelBase + V(0.5, 0, -4.5), speed = 3 },
			-- Gloom climbs to Kai.
			{ t = 3.0, a = "gloom", act = "move", to = HANG.Position + V(-2.9, -11.4, 2.6), dur = 2.0 },
			{ t = 5.0, a = "gloom", act = "climb", stop = true },
			{ t = 5.0, a = "gloom", act = "face", to = HANG.Position + V(-1.4, -9, 0), dur = 0.3 },
			{ t = 5.1, a = "gloom", act = "pose", pose = "grabWrist", dur = 0.3 },
			{ t = 5.1, a = "gloom", act = "expr", face = "strain" },
			{ t = 5.1, a = "kai", act = "expr", face = "strain" },
			{ t = 5.3, a = "gloom", act = "shake", body = true, amp = 0.06, dur = 1.3, armAmp = 7 },
			-- "Go, Gloom!" (reference for AI line 21).
			{ t = 5.8, a = "kai", act = "expr", face = "shout" },
			{
				t = 5.9,
				run = function(ctx)
					local kai = ctx.actors.kai
					local h = kai and Actors.part(kai, "Head")
					if h then
						Props.ripple(ctx.folder, CFrame.lookAt(h.Position, h.Position + V(0, -0.6, 1)))
					end
				end,
			},
			-- One gold spark.
			{ t = 6.6, a = "gloom", act = "spark" },
			{ t = 6.7, a = "gloom", act = "expr", face = "determined" },
			-- He grabs Kai and jumps as the cart snaps off.
			{ t = 7.2, a = "kai", act = "attach", to = "gloom", offset = CFrame.new(1.4, 0.3, -0.7) },
			{ t = 7.2, a = "kai", act = "pose", pose = "rest", dur = 0.2 },
			{ t = 7.2, a = "gloom", act = "pose", pose = "carry", dur = 0.2 },
			{
				t = 7.4,
				a = "gloom",
				act = "move",
				to = A.candy + V(-1, 3.2, 3.6),
				dur = 1.8,
				ease = "linear",
				arc = 9,
				face = A.candy + V(-1, 3.2, 10),
			},
			{
				t = 7.4,
				run = function(ctx)
					local cart = ctx.carts.top
					ctx.props.tipping = false
					local from = cart.model:GetPivot()
					local g = ctx:ground(A.fallenCart.X, A.fallenCart.Z)
					local to = CFrame.new(A.fallenCart.X, g + 2.1, A.fallenCart.Z) * CFrame.Angles(0, 0.4, math.rad(90))
					local t0 = ctx.t
					ctx:every(function(t)
						local a = math.clamp((t - t0) / 1.6, 0, 1)
						local p = from.Position:Lerp(to.Position, a)
						local y = from.Position.Y + (to.Position.Y - from.Position.Y) * a * a
						cart.model:PivotTo(CFrame.new(p.X, y, p.Z) * from.Rotation:Lerp(to.Rotation, a))
						return a >= 1
					end)
				end,
			},
			{
				t = 9.0,
				run = function(ctx)
					ctx:impact(0.1, 0.25) -- the empty cart clangs onto the grass
				end,
			},
			-- Pink puff.
			{
				t = 9.2,
				run = function(ctx)
					local g = ctx:ground(A.candy.X, A.candy.Z)
					Props.pinkPuff(ctx.folder, V(A.candy.X - 0.5, g + 4, A.candy.Z + 2))
					ctx:impact(0.3, 0.35)
				end,
			},
			{ t = 9.2, a = "kai", act = "detach" },
			{
				t = 9.25,
				a = "kai",
				act = "move",
				to = A.candy + V(-2.6, 0, 4.2),
				ground = true,
				dur = 0.25,
				face = A.candy + V(-2.6, 0, 20),
			},
			{ t = 9.5, a = { "kai", "gloom" }, act = "sit", drop = 1.2 },
			{ t = 9.5, a = { "kai", "gloom" }, act = "fluff" },
			{ t = 9.6, a = "gloom", act = "pose", pose = "rest", dur = 0.3, keep = true },
			{ t = 9.8, a = "gloom", act = "expr", face = "flat" },
			{ t = 9.8, a = "kai", act = "expr", face = "shocked" },
			{ t = 10.4, a = "cw*", act = "face", to = A.candy, dur = 0.4, jitter = 0.4 },
			{ t = 10.4, a = "cw*", act = "look", pitch = 0, deg = 0, jitter = 0.4 },
			{ t = 11.5, a = "kai", act = "look", deg = 35, pitch = -15 },
			{ t = 12.0, a = "kai", act = "expr", face = "smile" },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = HANG.Position + V(8.5, -5, 18), look = HANG.Position + V(0, -6.5, 0), fov = 42 },
					{ t = 2.0, pos = HANG.Position + V(8.5, -5, 18), look = HANG.Position + V(0, -6.5, 0), fov = 42 },
					{
						t = 4.8,
						pos = HANG.Position + V(7, -7.5, 16.5),
						look = { mix = { head("kai"), head("gloom") } },
						fov = 44,
					},
					{
						t = 7.4,
						pos = HANG.Position + V(5, -10, 14),
						look = { mix = { head("kai"), head("gloom") } },
						fov = 40,
					},
					{ t = 9.2, pos = HANG.Position + V(17, -30, 37), look = torso("gloom"), fov = 52, ease = "linear" },
					{ t = 10.6, pos = A.candy + V(1.5, 6, 17), look = A.candy + V(-1, 2.5, 3), fov = 45 },
					{ t = 15, pos = A.candy + V(1, 5.5, 15), look = A.candy + V(-1, 2.5, 3), fov = 45 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 10
	{
		id = "R11",
		lines = { 11 },
		title = "Top-down: the foam finger falls; the headband girl catches it",
		wheel = true,
		duration = 6,
		setup = function(ctx)
			addCart(ctx, TIP, 2)
		end,
		actors = {
			{ id = "kai", template = "Kai", cf = kaiHangCF, expr = "shocked" },
			{ id = "girl", template = "HeadbandGirl", at = A.wheelBase + V(0.4, 0, -6), face = FC },
		},
		crowds = {
			{
				group = "cw",
				count = 12,
				center = A.wheelBase + V(0, 0, -1),
				size = Vector2.new(14, 6),
				face = FC,
				seed = 22,
			},
		},
		ready = function(ctx)
			hangKai(ctx)
		end,
		actions = {
			{ t = 0.2, a = { "cw*", "girl" }, act = "lookUp", deg = 40, jitter = 0.4 },
			{
				t = 1.1,
				run = function(ctx)
					dropFinger(ctx, "girl", 1.5)
				end,
			},
			{ t = 1.8, a = "girl", act = "walk", to = A.wheelBase + V(0.4, 0, -7), speed = 2.5 },
			{ t = 1.9, a = "girl", act = "pose", pose = "reachUp", dur = 0.35 },
			{ t = 3.0, a = "cw*", act = "cheer", jitter = 0.4 },
			{ t = 3.2, a = "girl", act = "pose", pose = "fingerUp", dur = 0.4 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = HANG.Position + V(-0.1, -1.8, 3.6), look = A.wheelBase + V(0.2, 4, -5), fov = 60 },
					{ t = 6, pos = HANG.Position + V(0, -2.4, 3.8), look = A.wheelBase + V(0.4, 4, -6), fov = 58 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 11
	{
		id = "R12",
		lines = { 12 },
		title = "Max hovers calmly above the cart, arms crossed",
		wheel = true,
		duration = 6,
		setup = function(ctx)
			addCart(ctx, TIP, 2)
		end,
		actors = {
			{ id = "kai", template = "Kai", cf = kaiHangCF, finger = false, expr = "shocked" },
			{
				id = "max",
				template = "MaxShine",
				at = MAX_ABOVE,
				air = MAX_ABOVE.Y,
				face = HANG.Position + V(0, 0, 10),
				pose = "crossArms",
				expr = "smug",
				bob = 0.22,
			},
		},
		ready = function(ctx)
			hangKai(ctx)
			local max = ctx.actors.max
			if max then
				Actors.setJoint(max, "N", CFrame.Angles(math.rad(22), 0, 0), 0) -- looking down at Kai
			end
		end,
		actions = {
			{ t = 2.5, a = "kai", act = "lookUp", deg = 45 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = HANG.Position + V(0.6, -4.6, 2.4), look = torso("max"), fov = 50 },
					{ t = 6, pos = HANG.Position + V(0.8, -4.4, 2.7), look = torso("max"), fov = 48 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 12
	{
		id = "R13+R14",
		lines = { 13, 14 },
		title = "Over Kai's shoulder Max lifts his glove | CUT | glove macro, counter 4,812 -> 4,830",
		cutAt = 6,
		wheel = true,
		duration = 12,
		setup = function(ctx)
			addCart(ctx, TIP, 2)
		end,
		actors = {
			{ id = "kai", template = "Kai", cf = kaiHangCF, finger = false, expr = "shocked" },
			{
				id = "max",
				template = "MaxShine",
				-- South-west of the cart, where the tipped roof does not hide him.
				at = HANG.Position + V(-3, 0, 5),
				air = HANG.Position.Y + 1.5,
				face = HANG.Position,
				pose = "hover",
				bob = 0.15,
				counter = 4812,
			},
		},
		ready = function(ctx)
			hangKai(ctx)
		end,
		actions = {
			{ t = 1.0, a = "max", act = "pose", pose = "glove", dur = 0.6, keep = true },
			{ t = 1.0, a = "max", act = "expr", face = "smug" },
			{ t = 1.4, a = "kai", act = "look", pitch = -35, deg = -15 },
			{ t = 6.0, a = "max", act = "pose", pose = "glove", dur = 0, keep = true },
			{ t = 6.0, a = "max", act = "float", amp = 0.04, freq = 0.4 },
			{ t = 7.0, a = "max", act = "counter", from = 4812, to = 4830, dur = 3 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = HANG.Position + V(-0.9, -4.6, -2.6), look = torso("max"), fov = 40 },
					{ t = 1.2, pos = HANG.Position + V(-0.9, -4.6, -2.6), look = torso("max"), fov = 40 },
					{
						t = 5.0,
						pos = HANG.Position + V(-1.3, -3.0, 0.6),
						look = { actor = "max", part = "Glove" },
						fov = 26,
					},
					{
						t = 6.0,
						pos = HANG.Position + V(-1.35, -2.9, 0.8),
						look = { actor = "max", part = "Glove" },
						fov = 25,
					},
				},
			},
			{
				at = 6,
				keys = {
					{ t = 0, pos = gloveCam(2.6, 0.15, 0.35), look = GLOVE_LOOK, fov = 20 },
					{ t = 6, pos = gloveCam(2.4, 0.22, 0.15), look = GLOVE_LOOK, fov = 20 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 13
	{
		id = "R18",
		lines = { 18 },
		title = "Max points at Gloom on the frame: the whole fair boos",
		wheel = true,
		duration = 6,
		setup = function(ctx)
			addCart(ctx, TIP, 2)
		end,
		actors = {
			{ id = "kai", template = "Kai", cf = kaiHangCF, finger = false },
			{
				id = "gloom",
				template = "Gloom",
				cf = function()
					return CFrame.lookAt(GLOOM_ON_FRAME, GLOOM_ON_FRAME + V(0, 0, -1))
				end,
				base = "climb",
			},
			{
				id = "max",
				template = "MaxShine",
				at = MAX_POINTING,
				air = MAX_POINTING.Y,
				face = A.wheelBase,
				pose = "hover",
				bob = 0.2,
			},
		},
		crowds = {
			{
				group = "cw",
				count = 16,
				center = A.wheelBase + V(0, 0, 1),
				size = Vector2.new(18, 7),
				face = FC,
				seed = 23,
			},
		},
		ready = function(ctx)
			hangKai(ctx)
		end,
		actions = {
			{ t = 0.2, a = "cw*", act = "lookUp", deg = 30, jitter = 0.4 },
			{ t = 0.8, a = "max", act = "face", to = GLOOM_ON_FRAME, dur = 0.3 },
			{ t = 0.9, a = "max", act = "point", pose = "pointDown" },
			{ t = 0.9, a = "max", act = "expr", face = "shout" },
			{ t = 1.4, a = "cw*", act = "face", to = GLOOM_ON_FRAME, dur = 0.4, jitter = 0.4 },
			{
				t = 1.6,
				a = "cw*",
				act = "boo",
				puffs = 3,
				every = 0.7,
				toward = torso("gloom"),
				dur = 3.5,
				jitter = 0.5,
			},
			{ t = 2.2, a = "gloom", act = "gray", level = 0.35, dur = 1.2, dark = true },
			{ t = 2.4, a = "max", act = "expr", face = "smug" },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.wheelBase + V(4, 3.2, 23), look = FC + V(5.5, -9, 3), fov = 70 },
					{ t = 6, pos = A.wheelBase + V(4, 3.6, 21), look = FC + V(5.5, -8, 3), fov = 70 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 14
	{
		id = "R19",
		lines = { 19 },
		title = "Split-frame halves: Gloom drains darker | CUT | the glove counter spins fast",
		cutAt = 6,
		wheel = true,
		duration = 12,
		setup = function(ctx)
			addCart(ctx, TIP, 2)
		end,
		actors = {
			{ id = "kai", template = "Kai", cf = kaiHangCF, finger = false },
			{
				id = "gloom",
				template = "Gloom",
				cf = function()
					return CFrame.lookAt(GLOOM_ON_FRAME, GLOOM_ON_FRAME + V(0, 0, -1))
				end,
				base = "climb",
				expr = "strain",
			},
			{
				id = "max",
				template = "MaxShine",
				at = MAX_POINTING,
				air = MAX_POINTING.Y,
				face = A.wheelBase,
				pose = "glove",
				bob = 0.04,
				counter = 4830,
			},
		},
		ready = function(ctx)
			hangKai(ctx)
			puffStream(ctx, 0.6, 5.4, 0.3, function()
				local g = ctx.actors.gloom
				return if g then g.root.Position else GLOOM_ON_FRAME
			end, 2.5)
			counterSpin(ctx, "max", 7.0, 11.0, 4830, 6480)
		end,
		actions = {
			{ t = 1.4, a = "gloom", act = "gray", level = 0.3, dur = 0.5, dark = true },
			{ t = 2.6, a = "gloom", act = "gray", level = 0.55, dur = 0.5, dark = true },
			{ t = 3.8, a = "gloom", act = "gray", level = 0.8, dur = 0.5, dark = true },
			{ t = 3.8, a = "gloom", act = "shake", body = true, amp = 0.04, dur = 1.6, armAmp = 4 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = GLOOM_ON_FRAME + V(6.2, -1.3, 12.3), look = torso("gloom"), fov = 40 },
					{ t = 6, pos = GLOOM_ON_FRAME + V(5.2, -0.8, 10.8), look = torso("gloom"), fov = 40 },
				},
			},
			{
				at = 6,
				keys = {
					{ t = 0, pos = gloveCam(2.6, 0.15, 0.3), look = GLOVE_LOOK, fov = 20 },
					{ t = 6, pos = gloveCam(2.3, 0.2, 0.1), look = GLOVE_LOOK, fov = 20 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 15
	{
		id = "R24",
		lines = { 24 },
		title = "Max swoops down and lands arms up; the crowd cheers; Kai and Gloom in pink fluff",
		wheel = true,
		duration = 6,
		setup = function(ctx)
			local g = ctx:ground(A.candy.X, A.candy.Z)
			ctx.props.stand = Props.cottonCandyStand(
				ctx.folder,
				CFrame.lookAt(V(A.candy.X, g, A.candy.Z), V(A.candy.X, g, A.candy.Z + 1))
			)
			local cart = Props.ferrisCart(ctx.folder, HANG)
			local cg = ctx:ground(A.fallenCart.X, A.fallenCart.Z)
			cart.model:PivotTo(
				CFrame.new(A.fallenCart.X, cg + 2.1, A.fallenCart.Z) * CFrame.Angles(0, 0.4, math.rad(90))
			)
		end,
		actors = {
			{
				id = "kai",
				template = "Kai",
				at = A.candy + V(-2.6, 0, 4),
				face = A.candy + V(-2.6, 0, 30),
				finger = false,
				sit = true,
				fluff = true,
				expr = "flat",
			},
			{
				id = "gloom",
				template = "Gloom",
				at = A.candy + V(-0.6, 0, 2.8),
				face = A.candy + V(-0.6, 0, 30),
				sit = true,
				fluff = true,
				gray = 0.3,
				dark = true,
				expr = "flat",
			},
			{
				id = "max",
				template = "MaxShine",
				at = A.candy + V(6, 0, -14),
				air = 26,
				face = A.candy + V(-4.5, 0, 14),
				pose = "fly",
			},
		},
		crowds = {
			{
				group = "l",
				count = 7,
				center = A.candy + V(-13, 0, 10),
				size = Vector2.new(6, 8),
				face = A.candy + V(-4.5, 0, 14),
				seed = 31,
			},
			{
				group = "r",
				count = 7,
				center = A.candy + V(5.5, 0, 11),
				size = Vector2.new(6, 8),
				face = A.candy + V(-4.5, 0, 14),
				seed = 32,
			},
		},
		ready = function(ctx)
			local max = ctx.actors.max
			if max then
				max.cf = max.cf * CFrame.Angles(math.rad(-50), 0, 0)
			end
		end,
		actions = {
			{ t = 0.8, a = "max", act = "move", to = A.candy + V(-4.5, 6, 12), dur = 1.2, ease = "out" },
			{
				t = 2.0,
				a = "max",
				act = "move",
				to = A.candy + V(-4.5, 0, 14),
				ground = true,
				dur = 0.3,
				face = A.candy + V(-4.5, 0, 40),
			},
			{ t = 0.8, a = "max", act = "sparkle", dur = 5, rate = 30 },
			{ t = 2.2, a = "max", act = "pose", pose = "cheer", dur = 0.3 },
			{ t = 2.2, a = "max", act = "expr", face = "smile" },
			{
				t = 2.3,
				run = function(ctx)
					ctx:impact(0.12, 0.25)
				end,
			},
			{ t = 1.0, a = { "l*", "r*" }, act = "lookUp", deg = 30, jitter = 0.4 },
			{ t = 2.3, a = { "l*", "r*" }, act = "celebrate", hops = 5, sparkle = false, jitter = 0.4 },
			{ t = 2.6, a = "kai", act = "look", pitch = -10, deg = 20 },
			{ t = 3.0, a = "gloom", act = "pose", pose = "headDown", dur = 0.6, keep = true },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.candy + V(-5.5, 1.4, 24.5), look = A.candy + V(-4, 7, 4), fov = 58 },
					{ t = 2.2, pos = A.candy + V(-5.5, 1.4, 24.5), look = A.candy + V(-4, 5.2, 6), fov = 58 },
					{ t = 6, pos = A.candy + V(-5.4, 1.5, 23.5), look = A.candy + V(-4, 5.2, 6), fov = 58 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 16
	{
		id = "R26",
		lines = { 26 },
		title = "The headband girl gives back the foam finger and glances at Max's glove",
		wheel = true,
		duration = 7,
		setup = function(ctx)
			local g = ctx:ground(A.candy.X, A.candy.Z)
			ctx.props.stand = Props.cottonCandyStand(
				ctx.folder,
				CFrame.lookAt(V(A.candy.X, g, A.candy.Z), V(A.candy.X, g, A.candy.Z + 1))
			)
		end,
		actors = {
			{
				id = "kai",
				template = "Kai",
				at = A.candy + V(-6, 0, 7),
				face = A.candy + V(-2.5, 0, 8.5),
				finger = false,
				fluff = true,
				expr = "flat",
			},
			{ id = "girl", template = "HeadbandGirl", at = A.candy + V(-2.5, 0, 8.5), face = A.candy + V(-6, 0, 7) },
			{ id = "max", template = "MaxShine", at = A.candy + V(-8.5, 0, -3), face = A.candy + V(-8.5, 0, 20) },
		},
		crowds = {
			{
				group = "f",
				count = 6,
				center = A.candy + V(-8.5, 0, -6.5),
				size = Vector2.new(12, 2),
				face = A.candy + V(-8.5, 0, -3),
				seed = 41,
			},
		},
		ready = function(ctx)
			local girl = ctx.actors.girl
			local arm = girl and Actors.part(girl, "Right Arm")
			if arm then
				local finger = Props.foamFinger(ctx.folder, arm.CFrame)
				ctx.props.finger = finger
				ctx.props.fingerHolder = "girl"
				ctx:every(function()
					local holder = ctx.actors[ctx.props.fingerHolder]
					local a = holder and Actors.part(holder, "Right Arm")
					if a and finger.Parent then
						finger:PivotTo(a.CFrame * inHand(holder.scale))
					end
					return finger.Parent == nil
				end)
			end
		end,
		actions = {
			{ t = 0.4, a = "max", act = "wave" },
			{ t = 0.4, a = "f*", act = "cheer", jitter = 0.5 },
			{ t = 0.9, a = "girl", act = "pose", pose = "holdOut", dur = 0.5 },
			{ t = 2.0, a = "girl", act = "look", deg = -45, pitch = 5, dur = 0.4 },
			{ t = 2.3, a = "girl", act = "expr", face = "whisper" },
			{ t = 2.6, a = "max", act = "pose", pose = "glove", dur = 0.4, keep = true },
			{ t = 3.0, a = "kai", act = "expr", face = "shocked" },
			{ t = 3.2, a = "kai", act = "pose", pose = "takeFinger", dur = 0.4 },
			{
				t = 3.8,
				run = function(ctx)
					-- The finger changes hands: Kai has his own again.
					if ctx.props.finger then
						ctx.props.finger:Destroy()
					end
					local kai = ctx.actors.kai
					if kai then
						Actors.setFinger(kai, true)
					end
				end,
			},
			{ t = 3.8, a = "girl", act = "pose", pose = "rest", dur = 0.4 },
			{ t = 4.6, a = "girl", act = "look", deg = 0, pitch = 0, dur = 0.4 },
			{ t = 4.6, a = "kai", act = "expr", face = "flat" },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.candy + V(-0.5, 4.4, 15.5), look = A.candy + V(-4.2, 3.7, 7.8), fov = 45 },
					{ t = 1.8, pos = A.candy + V(-0.5, 4.4, 15.5), look = A.candy + V(-4.2, 3.7, 7.8), fov = 45 },
					{
						t = 4.8,
						pos = A.candy + V(-1.4, 4.2, 13.6),
						look = { mix = { head("girl"), head("kai") }, w = 0.35 },
						fov = 38,
					},
					{
						t = 7,
						pos = A.candy + V(-1.5, 4.2, 13.3),
						look = { mix = { head("girl"), head("kai") }, w = 0.4 },
						fov = 37,
					},
				},
			},
		},
	},
	-------------------------------------------------------------------- 17
	{
		id = "R28",
		lines = { 28 },
		title = "Gold sparkles rise off the crowd and stream into Max",
		wheel = true,
		duration = 5,
		actors = {
			{
				id = "max",
				template = "MaxShine",
				at = A.wheelBase + V(6, 0, -5),
				air = 21,
				face = A.wheelBase + V(6, 0, 30),
				pose = "armsOut",
				bob = 0.2,
			},
		},
		crowds = {
			{
				group = "cw",
				count = 16,
				center = A.wheelBase + V(4, 0, 4),
				size = Vector2.new(18, 6),
				face = A.wheelBase + V(6, 0, -5),
				seed = 51,
			},
		},
		ready = function(ctx)
			local nextT = 0.4
			ctx:every(function(t)
				if t > 4.4 or t < nextT then
					return nil
				end
				nextT = t + 0.07
				local ids = {}
				for _, id in ctx.order do
					if string.sub(id, 1, 2) == "cw" then
						table.insert(ids, id)
					end
				end
				local fan = ctx.actors[ids[ctx.rng:NextInteger(1, #ids)]]
				local maxActor = ctx.actors.max
				local fh = fan and Actors.part(fan, "Head")
				local mt = maxActor and Actors.part(maxActor, "Torso")
				if fh and mt then
					local spark = Props.part(
						ctx.folder,
						"Sparkle",
						Vector3.one * 0.35,
						CFrame.new(fh.Position + V(0, 1, 0)),
						Color3.fromRGB(255, 210, 80),
						{ shape = Enum.PartType.Ball, material = Enum.Material.Neon, shadow = false }
					)
					local tween = TweenService:Create(
						spark,
						TweenInfo.new(1.3, Enum.EasingStyle.Sine, Enum.EasingDirection.In),
						{ Position = mt.Position, Size = Vector3.one * 0.15 }
					)
					tween:Play()
					tween.Completed:Connect(function()
						spark:Destroy()
					end)
				end
				return nil
			end)
			-- Max glows brighter as the sparkles arrive.
			local max = ctx.actors.max
			local light = max and max.model:FindFirstChildWhichIsA("PointLight", true)
			if light then
				TweenService:Create(light, TweenInfo.new(4, Enum.EasingStyle.Sine), { Brightness = 4, Range = 18 })
					:Play()
			end
		end,
		actions = {
			{ t = 0.2, a = "cw*", act = "cheer", jitter = 0.4 },
			{ t = 0.6, a = "max", act = "sparkle", dur = 4.4, rate = 45 },
			{ t = 0.8, a = "max", act = "expr", face = "smug" },
			{ t = 1.0, a = "cw*", act = "jump", jitter = 0.6 },
			{ t = 2.4, a = "cw*", act = "jump", jitter = 0.6 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.wheelBase + V(5, 3.5, 27), look = A.wheelBase + V(4.5, 6, 3), fov = 60 },
					{ t = 0.6, pos = A.wheelBase + V(5, 3.5, 27), look = A.wheelBase + V(4.5, 6, 3), fov = 60 },
					{ t = 5, pos = A.wheelBase + V(5, 4, 26), look = A.wheelBase + V(5.5, 18, -4), fov = 60 },
				},
			},
		},
	},
	-------------------------------------------------------------------- 18
	{
		id = "R29",
		lines = { 29 },
		title = "Kai's face (same framing as shot 1) turns the foam finger to point where Gloom walked",
		wheel = true,
		duration = 5,
		actors = {
			{
				id = "kai",
				template = "Kai",
				at = V(FC.X + 34, 0, FC.Z + 11),
				face = V(FC.X + 60, 0, FC.Z + 11),
				expr = "flat",
			},
			{
				id = "gloom",
				template = "Gloom",
				at = V(FC.X + 9, 0, FC.Z + 15),
				face = V(FC.X + 9, 0, FC.Z + 40),
				pose = "headDown",
			},
			{
				id = "max",
				template = "MaxShine",
				at = V(FC.X + 14, 0, FC.Z + 7.5),
				air = 5.5,
				face = V(FC.X + 60, 0, FC.Z + 9),
				pose = "hover",
				bob = 0.15,
			},
		},
		actions = {
			{ t = 0.5, a = "gloom", act = "walk", to = V(FC.X + 9, 0, FC.Z + 31), speed = 3 },
			{ t = 2.0, a = "kai", act = "expr", face = "determined" },
			{ t = 2.1, a = "kai", act = "look", deg = -30, pitch = 0, dur = 0.5 },
			{ t = 2.4, a = "kai", act = "point", pose = "pointRight", dur = 0.6 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{
						t = 0,
						pos = { actor = "kai", offset = V(4.8, 1.4, -0.1) },
						look = { actor = "kai", offset = V(0, 1.3, 0) },
						fov = 30,
					},
					{
						t = 5,
						pos = { actor = "kai", offset = V(4.3, 1.4, -0.1) },
						look = { actor = "kai", offset = V(0, 1.3, 0) },
						fov = 30,
					},
				},
			},
		},
	},
	-------------------------------------------------------------------- 19
	{
		id = "TAG",
		lines = {},
		title = "End-card background: Kai raises the foam finger to camera",
		duration = 7,
		actors = {
			{ id = "kai", template = "Kai", at = A.plazaNorth, face = A.plazaNorth + V(0, 0, 20) },
		},
		actions = {
			{ t = 1.0, a = "kai", act = "pose", pose = "fingerToCamera", dur = 0.5 },
			{ t = 1.0, a = "kai", act = "expr", face = "smile" },
			{ t = 1.3, a = "kai", act = "jump", height = 0.8, dur = 0.45 },
		},
		camera = {
			{
				at = 0,
				keys = {
					{ t = 0, pos = A.plazaNorth + V(0, 4.3, 9), look = A.plazaNorth + V(0, 3.6, 0), fov = 45 },
					{ t = 7, pos = A.plazaNorth + V(0, 4.3, 9), look = A.plazaNorth + V(0, 3.6, 0), fov = 45 },
				},
			},
		},
	},
}

-- Key labels, in order: scenes 1-10 on 1..9, 0; scenes 11-19 on Shift+1..9.
Scenes.KEYS = {
	"1",
	"2",
	"3",
	"4",
	"5",
	"6",
	"7",
	"8",
	"9",
	"0",
	"Shift+1",
	"Shift+2",
	"Shift+3",
	"Shift+4",
	"Shift+5",
	"Shift+6",
	"Shift+7",
	"Shift+8",
	"Shift+9",
}

-- AI shots of Part 1 (not recorded here).
Scenes.AI_GAPS = {
	{ line = 1, source = "SEEDANCE", note = "Kai hangs from the tipped cart, Max glows behind (start frame S-01)" },
	{ line = 5, source = "LITE", note = "Crossing guard stops the truck (start frame: scene P05)" },
	{ line = 10, source = "SEEDANCE", note = "Click and tip (start frame and reference: SET 0-2.5 s)" },
	{ line = 15, source = "LITE", note = "Kai's eyes go from the button to the cracked hinge" },
	{ line = 16, source = "LITE", note = 'Max whispers "Not yet. Bigger."' },
	{ line = 17, source = "SEEDANCE", note = "Gloom climbs the wheel" },
	{ line = 20, source = "LITE", note = "Gloom grips Kai's wrist, arms shaking (reference: SET 5-6.6 s)" },
	{ line = 21, source = "SEEDANCE", note = 'Kai yells "Go, Gloom!" (reference: SET 5.8 s)' },
	{ line = 22, source = "SEEDANCE", note = "One gold spark, the leap, the cart snaps (reference: SET 6.6-9 s)" },
	{ line = 23, source = "LITE", note = "Crash into the cotton candy stand, pink puff (reference: SET 9-11 s)" },
	{ line = 25, source = "LITE", note = 'Gloom in pink fluff: "Nobody\'s cheered for me in three years."' },
	{ line = 27, source = "LITE", note = "Max pats Kai's head for the cameras" },
}

function Scenes.totalSeconds(): number
	local total = 0
	for _, s in Scenes.list do
		total += s.duration
	end
	return total
end

-- Length of the F2 run: every scene plus a black gap before, between and after.
function Scenes.autoRunSeconds(): number
	return Scenes.totalSeconds() + FilmConfig.GAP_SECONDS * (#Scenes.list + 1)
end

return Scenes
