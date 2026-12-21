--[[
	Welcome
	-------
	The friends-first welcome around the spawn pad:
	  * a royal ring round the spawn pad,
	  * a big "WELCOME TO BRIGHTVILLE" arch just north of the spawn (between
	    the spawn and the fountain), so it frames the plaza in the very first
	    camera view,
	  * a tips board beside the spawn that says what to do,
	  * a fingerpost pointing at the photo spot, the dance stage, the play
	    park and the rooftop run.
	The quick-start arrow to the first Cheer Star is drawn by the client
	(src/client/City.client.luau).

	All text is original and fixed: no player-typed text anywhere.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Layout = require(ReplicatedStorage.Shared.Layout)
local Geometry = require(ReplicatedStorage.Shared.Geometry)
local CityParts = require(script.Parent.CityParts)

local C = Layout.Colors
local FLOOR = Layout.FLOOR_Y
local part, trim, standing = CityParts.part, CityParts.trim, CityParts.standing

local Welcome = {}

-- Where the city pieces near the spawn go (ground X/Z).
Welcome.ARCH_Z = 21 -- between the spawn (z 30) and the fountain rim (z 9)
Welcome.ARCH_HALF = 7.5 -- posts at x = -7.5 and 7.5
Welcome.TIPS = Vector3.new(-11, 0, 37)
Welcome.FINGERPOST = Vector3.new(5, 0, 44)

Welcome.TIPS_LINES = {
	"1  Grab gold CHEER STARS for Glow",
	"2  Talk to heroes with a ! for quests",
	"3  Video codes go in the CODES booth",
	"4  Strike a pose at the PHOTO SPOT",
	"5  Dance on the DANCE STAGE",
	"6  Bounce in the PLAY PARK (west)",
	"7  Climb the ROOFTOP RUN by the gym",
}

local function arch(parent: Instance)
	local m = CityParts.model(parent, "WelcomeArch")
	local z = Welcome.ARCH_Z
	local half = Welcome.ARCH_HALF
	local postH = 10
	for _, x in { -half, half } do
		standing(m, "ArchFoot", Vector3.new(2.2, 0.8, 2.2), x, FLOOR, z, C.White, { material = Enum.Material.Marble })
		standing(m, "ArchPost", Vector3.new(1.4, postH, 1.4), x, FLOOR, z, C.Royal)
		standing(m, "ArchBand", Vector3.new(1.6, 0.5, 1.6), x, FLOOR + 3, z, C.Gold, trim())
	end
	local top = FLOOR + postH
	part(m, "ArchBar", Vector3.new(half * 2 + 2, 1, 1.6), CFrame.new(0, top + 0.5, z), C.Gold)
	local board = part(m, "ArchBoard", Vector3.new(half * 2 + 3, 3.4, 0.6), CFrame.new(0, top + 2.7, z), C.Royal, {
		castShadow = false,
	})
	-- The +Z face looks at the spawn; the -Z face at the fountain.
	CityParts.sign(board, Enum.NormalId.Back, "WELCOME TO BRIGHTVILLE", C.White)
	CityParts.sign(board, Enum.NormalId.Front, "HAVE FUN, HERO!", C.White)
	part(m, "ArchBoardTrim", Vector3.new(half * 2 + 3.4, 0.3, 0.8), CFrame.new(0, top + 4.55, z), C.Gold, trim())
	-- A gold star on top.
	local starCF = CFrame.new(0, top + 6.6, z)
	for _, spec in Geometry.star(starCF, 1.8, 0.75, 0.4) do
		part(m, "ArchStar", spec.size, spec.cframe, C.Gold, {
			className = spec.className,
			shape = spec.shape,
			material = Enum.Material.Neon,
			canCollide = false,
			castShadow = false,
		})
	end
end

local function spawnRing(parent: Instance)
	-- A flat ring round the 8 x 8 spawn pad (the pad covers the middle).
	local sp = Layout.Spawn
	CityParts.disc(parent, "SpawnRing", 13, 0.06, sp.X, 0.31, sp.Z, C.Royal, trim())
	CityParts.disc(parent, "SpawnRingEdge", 13.8, 0.05, sp.X, 0.3, sp.Z, C.Gold, trim())
end

local function tipsBoard(parent: Instance)
	local m = CityParts.model(parent, "TipsBoard")
	local at = Welcome.TIPS
	local look = Vector3.new(-1, 0, 46) -- turned towards the spawn camera
	local base = CFrame.lookAt(Vector3.new(at.X, FLOOR, at.Z), Vector3.new(look.X, FLOOR, look.Z))
	local w, h, bottom = 8.5, 6.6, 1.8
	for _, dx in { -w / 2 + 0.6, w / 2 - 0.6 } do
		part(m, "TipsLeg", Vector3.new(0.5, bottom + h, 0.5), base * CFrame.new(dx, (bottom + h) / 2, 0.3), C.White)
	end
	local board = part(
		m,
		"TipsBoard",
		Vector3.new(w, h, 0.4),
		base * CFrame.new(0, bottom + h / 2, 0),
		Color3.fromRGB(255, 248, 232),
		{ castShadow = false }
	)
	part(m, "TipsTop", Vector3.new(w + 0.4, 0.4, 0.6), base * CFrame.new(0, bottom + h + 0.2, 0), C.Royal, trim())

	-- The board's Front face looks at `look`.
	local gui = Instance.new("SurfaceGui")
	gui.Face = Enum.NormalId.Front
	gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
	gui.PixelsPerStud = 50
	gui.LightInfluence = 0
	gui.Parent = board
	local title = Instance.new("TextLabel")
	title.Size = UDim2.fromScale(0.94, 0.16)
	title.Position = UDim2.fromScale(0.03, 0.02)
	title.BackgroundTransparency = 1
	title.Font = Enum.Font.FredokaOne
	title.TextScaled = true
	title.TextColor3 = C.Royal
	title.Text = "WHAT TO DO HERE"
	title.Parent = gui
	local n = #Welcome.TIPS_LINES
	for k, line in Welcome.TIPS_LINES do
		local label = Instance.new("TextLabel")
		label.Size = UDim2.fromScale(0.92, 0.78 / n)
		label.Position = UDim2.fromScale(0.05, 0.19 + (k - 1) * 0.8 / n)
		label.BackgroundTransparency = 1
		label.Font = Enum.Font.GothamBold
		label.TextScaled = true
		label.TextXAlignment = Enum.TextXAlignment.Left
		label.TextColor3 = C.Dark
		label.Text = line
		label.Parent = gui
	end
end

local function fingerpost(parent: Instance)
	local m = CityParts.model(parent, "Fingerpost")
	local at = Welcome.FINGERPOST
	standing(m, "SignPost", Vector3.new(0.6, 12, 0.6), at.X, FLOOR, at.Z, C.White)
	standing(m, "SignCap", Vector3.new(1, 0.6, 1), at.X, FLOOR + 12, at.Z, C.Gold)
	local targets = {
		{ "PHOTO SPOT", Vector3.new(-32, 0, 30), C.Gold },
		{ "DANCE STAGE", Layout.DanceStage.center, Color3.fromRGB(255, 110, 160) },
		{ "PLAY PARK", Vector3.new(-132, 0, 33), Color3.fromRGB(90, 200, 120) },
		{ "ROOFTOP RUN", Vector3.new(160, 0, 40), C.Red },
	}
	for k, t in targets do
		local dir = Vector3.new(t[2].X - at.X, 0, t[2].Z - at.Z).Unit
		local y = FLOOR + 6.2 + (k - 1) * 1.35
		local center = Vector3.new(at.X, y, at.Z) + dir * 3.1
		-- Local X points at the place; Front (-Z) and Back (+Z) carry the text.
		local cf = CFrame.fromMatrix(center, dir, Vector3.yAxis)
		local arm = part(m, "SignArm", Vector3.new(5.6, 1.05, 0.25), cf, t[3], { castShadow = false })
		-- Seen from the Front face the tip (+X) is on the viewer's left, and
		-- from the Back face on the right.
		CityParts.sign(arm, Enum.NormalId.Front, "< " .. t[1], C.White)
		CityParts.sign(arm, Enum.NormalId.Back, t[1] .. " >", C.White)
	end
end

function Welcome.build(parent: Instance): Model
	local m = CityParts.model(parent, "Welcome")
	spawnRing(m)
	arch(m)
	tipsBoard(m)
	fingerpost(m)
	return m
end

return Welcome
