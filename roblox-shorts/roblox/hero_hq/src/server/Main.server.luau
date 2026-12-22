--[[
	Blokko Hero HQ - server entry point
	-----------------------------------
	Order matters:
	  1. Build the world first (fast, no waiting) so players land on solid ground.
	  2. Build/wire the NPCs.
	  3. Start saving/loading, pets and the code box.
]]

local WorldBuilder = require(script.Parent.WorldBuilder)
local NPCs = require(script.Parent.NPCs)
local DataService = require(script.Parent.DataService)
local PetService = require(script.Parent.PetService)
local CodeService = require(script.Parent.CodeService)

local function step(name: string, fn: () -> ())
	local ok, err = pcall(fn)
	if not ok then
		warn(string.format("[HeroHQ] %s failed: %s", name, tostring(err)))
	end
end

step("WorldBuilder", function()
	WorldBuilder.build()
end)
step("NPCs", NPCs.init)
step("Decor", require(script.Parent.world.Decor).init)
step("CityBuild", require(script.Parent.city.City).build)
-- New districts (Dec 21): each module builds only inside its own Zones rect.
local function district(folder: string, moduleName: string, fnName: string): () -> ()
	return function()
		local f = script.Parent:FindFirstChild(folder)
		local m = f and f:FindFirstChild(moduleName)
		if m then
			(require(m) :: any)[fnName]()
		end
	end
end
step("BoardwalkBuild", district("boardwalk", "Boardwalk", "build"))
step("LandmarksBuild", district("landmarks", "Landmarks", "build"))
step("MiniGamesBuild", district("minigames", "MiniGames", "build"))
step("CityRPBuild", district("cityrp", "CityRP", "build"))
step("HomesBuild", district("homes", "Homes", "build"))
step("VehiclesBuild", district("vehicles", "Vehicles", "build"))
step("StreetLifeBuild", district("streetlife", "StreetLife", "build"))
step("IslandsBuild", district("islands", "Islands", "build"))
step("Life", require(script.Parent.world.Life).init)
step("DataService", DataService.init)
step("PetMeshes", require(game:GetService("ReplicatedStorage").Shared.PetModels).loadMeshes)
step("PetService", PetService.init)
step("HeldService", require(script.Parent.HeldService).init)
step("CodeBadges", require(script.Parent.CodeBadges).init)
step("CodeService", CodeService.init)
local GlowService = require(script.Parent.games.GlowService)
local StarService = require(script.Parent.games.StarService)
local QuestService = require(script.Parent.games.QuestService)
step("GlowService", GlowService.init)
step("StarService", StarService.init)
step("QuestService", QuestService.init)
step("HeroPark", require(script.Parent.world.HeroPark).init)
step("City", require(script.Parent.city.City).init)
step("Boardwalk", district("boardwalk", "Boardwalk", "init"))
step("Landmarks", district("landmarks", "Landmarks", "init"))
step("MiniGames", district("minigames", "MiniGames", "init"))
step("CityRP", district("cityrp", "CityRP", "init"))
step("Homes", district("homes", "Homes", "init"))
step("Vehicles", district("vehicles", "Vehicles", "init"))
step("StreetLife", district("streetlife", "StreetLife", "init"))
step("Islands", district("islands", "Islands", "init"))
step("TravelService", district("travel", "TravelService", "init"))
step("FilmService", require(script.Parent.FilmService).init)

print("[HeroHQ] Brightville is ready.")
