--[[
	DanceStage
	----------
	A small lit stage at Layout.DanceStage (east side of the plaza): a dark
	base with a 4 x 3 grid of floor tiles, a front step, two speaker stacks,
	a light truss with three spotlights and a "DANCE STAGE" board.

	The stage front (and its step) faces south (+Z), towards the plaza
	promenade, the same way the two Life dancers face.

	Tags (read by src/client/City.client.luau):
	  StageTile   floor tiles that pulse colours to the music (Neon at night)
	  StagePulse  speaker rings that pulse with the tiles
	The music itself is Life's "PlazaMusic" sound, which already sits on
	Layout.DanceStage.center. The client's MUSIC button mutes it locally.
]]

local CollectionService = game:GetService("CollectionService")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local CityParts = require(script.Parent.CityParts)

local C = Layout.Colors
local part, trim, standing = CityParts.part, CityParts.trim, CityParts.standing

local DanceStage = {}

local TILE_COLORS = {
	Color3.fromRGB(255, 110, 160),
	Color3.fromRGB(110, 190, 255),
	Color3.fromRGB(255, 210, 70),
	Color3.fromRGB(150, 230, 110),
	Color3.fromRGB(190, 140, 255),
}

function DanceStage.build(parent: Instance): Model
	local s = Layout.DanceStage
	local cx, cz = s.center.X, s.center.Z
	local w, h, d = s.size.X, s.size.Y, s.size.Z
	local x0, x1 = cx - w / 2, cx + w / 2
	local z0, z1 = cz - d / 2, cz + d / 2 -- z0 = back (north), z1 = front (south)
	local m = CityParts.model(parent, "DanceStage")

	-- Base: dark, with its top 0.2 below the tile tops.
	local baseTop = h - 0.2
	standing(m, "Base", Vector3.new(w, baseTop, d), cx, 0, cz, C.Dark)
	part(m, "FrontTrim", Vector3.new(w + 0.2, 0.3, 0.3), CFrame.new(cx, baseTop - 0.15, z1 + 0.1), C.Gold, trim())
	-- Front step (half height) so small avatars can walk up.
	standing(m, "Step", Vector3.new(w - 2, h / 2, 1.6), cx, 0, z1 + 0.8, Color3.fromRGB(70, 72, 90))

	-- Floor tiles: the front part of the stage (the back strip holds the gear).
	local cols, rows = 4, 3
	local tileZ0 = z0 + 2
	local tileW = (w - 0.4) / cols
	local tileD = (z1 - 0.2 - tileZ0) / rows
	local i = 0
	for r = 0, rows - 1 do
		for c = 0, cols - 1 do
			i += 1
			local tx = x0 + 0.2 + tileW * (c + 0.5)
			local tz = tileZ0 + tileD * (r + 0.5)
			local tile = part(
				m,
				"Tile",
				Vector3.new(tileW - 0.2, 0.2, tileD - 0.2),
				CFrame.new(tx, baseTop + 0.1, tz),
				TILE_COLORS[(i - 1) % #TILE_COLORS + 1],
				{ castShadow = false }
			)
			tile:SetAttribute("TileIndex", i)
			CollectionService:AddTag(tile, "StageTile")
		end
	end

	-- Truss posts at the back corners and a crossbar.
	local postH = 11
	local backZ = z0 + 0.6
	for _, x in { x0 + 0.6, x1 - 0.6 } do
		standing(m, "TrussPost", Vector3.new(0.8, postH, 0.8), x, baseTop, backZ, Color3.fromRGB(150, 156, 170), {
			material = Enum.Material.Metal,
		})
	end
	local barY = baseTop + postH + 0.4
	part(
		m,
		"TrussBar",
		Vector3.new(w, 0.8, 0.8),
		CFrame.new(cx, barY, backZ),
		Color3.fromRGB(150, 156, 170),
		{ material = Enum.Material.Metal, castShadow = false }
	)
	local board = part(
		m,
		"StageSign",
		Vector3.new(8, 1.8, 0.3),
		CFrame.new(cx, barY + 1.4, backZ),
		C.Royal,
		{ castShadow = false }
	)
	CityParts.sign(board, Enum.NormalId.Back, "DANCE STAGE", C.Gold) -- Back faces +Z (the front of the stage)
	CityParts.sign(board, Enum.NormalId.Front, "DANCE STAGE", C.Gold)

	-- Three stage lights hanging from the bar, aimed at the middle of the floor.
	local lightColors = { Color3.fromRGB(255, 120, 200), Color3.fromRGB(255, 240, 200), Color3.fromRGB(120, 200, 255) }
	for k, dx in { -4, 0, 4 } do
		local from = Vector3.new(cx + dx, barY - 0.9, backZ + 0.4)
		local aim = Vector3.new(cx + dx * 0.5, baseTop, cz + 1.5)
		local can = part(m, "StageLight", Vector3.new(1, 1, 1.4), CFrame.lookAt(from, aim), C.Dark, trim())
		part(
			m,
			"StageLens",
			Vector3.new(0.8, 0.8, 0.1),
			CFrame.lookAt(from, aim) * CFrame.new(0, 0, -0.72),
			lightColors[k],
			trim(Enum.Material.Neon)
		)
		local spot = Instance.new("SpotLight")
		spot.Face = Enum.NormalId.Front
		spot.Angle = 45
		spot.Range = 18
		spot.Brightness = 2
		spot.Color = lightColors[k]
		spot.Shadows = false
		spot.Parent = can
		CollectionService:AddTag(spot, "StageSpot")
	end

	-- Speaker stacks beside the posts (two boxes each, a ring on each front).
	for _, side in { -1, 1 } do
		local sx = if side < 0 then x0 + 2.4 else x1 - 2.4
		local y = baseTop
		for k, size in { Vector3.new(2.4, 2.6, 1.8), Vector3.new(2, 2, 1.6) } do
			local box =
				part(m, "Speaker", size, CFrame.new(sx, y + size.Y / 2, backZ + 0.6), Color3.fromRGB(30, 30, 38))
			local ringD = math.min(size.X, size.Y) * 0.72
			local ring = part(
				m,
				"SpeakerRing",
				Vector3.new(0.12, ringD, ringD),
				box.CFrame * CFrame.new(0, 0, size.Z / 2 + 0.06) * CFrame.Angles(0, math.rad(90), 0),
				TILE_COLORS[k],
				{
					shape = Enum.PartType.Cylinder,
					material = Enum.Material.Neon,
					canCollide = false,
					castShadow = false,
				}
			)
			CollectionService:AddTag(ring, "StagePulse")
			y += size.Y
		end
	end

	return m
end

return DanceStage
