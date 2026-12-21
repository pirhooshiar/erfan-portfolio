--[[
	Landmarks
	---------
	Starlight Hill (zone "StarlightHill", east of the school gym), the
	town-wide night lantern show and the wayfinding fingerposts.

	  build()  static parts, all under workspace.BrightvilleLandmarks
	           (skipped if that model already exists)
	  init()   runtime: the night loop, the lantern stand and telescope
	           prompts, and the LandmarkFX RemoteEvent. Safe with no players.

	Pieces: LandmarkSpec (positions), StarHill (hill, observatory, campfire,
	hangouts, walkway), Signposts (fingerposts), NightShow (runtime).
	Client effects: src/client/Landmarks.client.luau.
]]

local CityParts = require(script.Parent.Parent.city.CityParts)
local NightShow = require(script.Parent.NightShow)
local Signposts = require(script.Parent.Signposts)
local Spec = require(script.Parent.LandmarkSpec)
local StarHill = require(script.Parent.StarHill)

local Landmarks = {}

function Landmarks.build()
	if workspace:FindFirstChild(Spec.MODEL_NAME) then
		return
	end
	local before = CityParts.count
	local root = Instance.new("Model")
	root.Name = Spec.MODEL_NAME
	-- Where the client launches lanterns from, and the telescope's sky view.
	root:SetAttribute("LaunchPoint", Spec.LAUNCH)
	root:SetAttribute("CampfirePoint", Spec.CAMPFIRE)
	StarHill.build(root)
	Signposts.build(root)
	root:SetAttribute("PartCount", CityParts.count - before)
	root.Parent = workspace
end

local function findPrompt(root: Instance, name: string): ProximityPrompt?
	local p = root:FindFirstChild(name, true)
	return if p and p:IsA("ProximityPrompt") then p else nil
end

function Landmarks.init()
	local root = workspace:FindFirstChild(Spec.MODEL_NAME)
	if not root or not root:IsA("Model") then
		Landmarks.build()
		root = workspace:FindFirstChild(Spec.MODEL_NAME)
	end
	if not root or not root:IsA("Model") then
		return
	end
	local lights: { PointLight } = {}
	for _, d in root:GetDescendants() do
		if d:IsA("PointLight") and d:GetAttribute("LandmarkNight") == true then
			table.insert(lights, d)
		end
	end
	NightShow.start({
		model = root,
		telescopePrompt = findPrompt(root, "StarGaze"),
		lanternPrompt = findPrompt(root, "ReleaseLantern"),
		nightLights = lights,
	})
end

return Landmarks
