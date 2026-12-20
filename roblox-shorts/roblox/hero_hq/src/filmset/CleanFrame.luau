--[[
	CleanFrame (client)
	-------------------
	Makes the picture clean for a recording, and puts everything back after.

	While active, on this client only:
	  * every ScreenGui / BillboardGui / SurfaceGui in PlayerGui is off
	    (HUD, Glow bar, GlowQuests tracker and cards, NPC markers), except the
	    Film Director's own overlay;
	  * every BillboardGui in the world is off (speech bubbles, star markers);
	  * every text object in the world is hidden (signs, the giant screen
	    ticker); scene props and actors are left alone;
	  * ProximityPrompts, the Roblox core GUI, the top bar and the mouse icon
	    are off;
	  * the real NPCs (workspace.HeroNPCs), pets and the GlowQuests stars are
	    invisible; every player character is invisible and has no name tag.

	Nothing on the server is changed. enter() / exit() nest, so the F2 auto-run
	can hold the clean frame across all scenes.
]]

local Players = game:GetService("Players")
local ProximityPromptService = game:GetService("ProximityPromptService")
local RunService = game:GetService("RunService")
local StarterGui = game:GetService("StarterGui")
local UserInputService = game:GetService("UserInputService")

local FilmConfig = require(script.Parent.FilmConfig)

local CleanFrame = {}

local HIDE_ROOTS = { "HeroNPCs", "HeroHQ_MyGlowQuests", "ActivePets" }
local RENDER_STEP = "HeroHQ_FilmHideCharacters"

local depth = 0
local restoreList: { () -> () } = {}
local connections: { RBXScriptConnection } = {}
local seen: { [Instance]: boolean } = {}
local promptsWereEnabled = true
local mouseWasEnabled = true

local function sceneFolder(): Instance?
	return workspace:FindFirstChild(FilmConfig.SCENE_FOLDER)
end

local function isOurs(inst: Instance): boolean
	local folder = sceneFolder()
	if folder and inst:IsDescendantOf(folder) then
		return true
	end
	local player = Players.LocalPlayer
	local gui = player and player:FindFirstChild("PlayerGui")
	local director = gui and gui:FindFirstChild(FilmConfig.DIRECTOR_GUI)
	return director ~= nil and (inst == director or inst:IsDescendantOf(director))
end

-- Turns a property off and keeps it off while the clean frame is active.
local function holdProperty(inst: Instance, prop: string, value: any)
	if seen[inst] then
		return
	end
	seen[inst] = true
	local target = inst :: any
	local before = target[prop]
	-- Watched even if it is already off: scripts may switch it back on mid-scene.
	target[prop] = value
	table.insert(
		connections,
		inst:GetPropertyChangedSignal(prop):Connect(function()
			if depth > 0 and target[prop] ~= value then
				target[prop] = value
			end
		end)
	)
	table.insert(restoreList, function()
		if inst.Parent then
			target[prop] = before
		end
	end)
end

local function hideGuiThing(inst: Instance, inWorld: boolean)
	if isOurs(inst) then
		return
	end
	if inst:IsA("LayerCollector") then
		if inst:IsA("ScreenGui") or inst:IsA("BillboardGui") then
			holdProperty(inst, "Enabled", false)
		elseif inst:IsA("SurfaceGui") and not inWorld then
			holdProperty(inst, "Enabled", false)
		end
	elseif inWorld and (inst:IsA("TextLabel") or inst:IsA("TextButton") or inst:IsA("TextBox")) then
		holdProperty(inst, "Visible", false)
	end
end

local function hideWorldThing(inst: Instance)
	if isOurs(inst) then
		return
	end
	if inst:IsA("BasePart") or inst:IsA("Decal") then
		holdProperty(inst, "LocalTransparencyModifier", 1)
	elseif inst:IsA("Light") or inst:IsA("ParticleEmitter") or inst:IsA("Beam") or inst:IsA("Trail") then
		holdProperty(inst, "Enabled", false)
	elseif inst:IsA("LayerCollector") then
		holdProperty(inst, "Enabled", false)
	end
end

local function hideCharacters()
	for _, player in Players:GetPlayers() do
		local character = player.Character
		if character then
			for _, d in character:GetDescendants() do
				if d:IsA("BasePart") or d:IsA("Decal") then
					d.LocalTransparencyModifier = 1
				end
			end
			local humanoid = character:FindFirstChildOfClass("Humanoid")
			if humanoid and humanoid.DisplayDistanceType ~= Enum.HumanoidDisplayDistanceType.None then
				humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.None
			end
		end
	end
end

local function showCharacters()
	for _, player in Players:GetPlayers() do
		local character = player.Character
		if character then
			for _, d in character:GetDescendants() do
				if d:IsA("BasePart") or d:IsA("Decal") then
					d.LocalTransparencyModifier = 0
				end
			end
			local humanoid = character:FindFirstChildOfClass("Humanoid")
			if humanoid then
				humanoid.DisplayDistanceType = Enum.HumanoidDisplayDistanceType.Viewer
			end
		end
	end
end

-- Also hides a set of parts given by a scene (e.g. the real top Ferris cart).
function CleanFrame.hideParts(root: Instance)
	if depth <= 0 then
		return
	end
	hideWorldThing(root)
	for _, d in root:GetDescendants() do
		hideWorldThing(d)
	end
end

function CleanFrame.isActive(): boolean
	return depth > 0
end

function CleanFrame.enter()
	depth += 1
	if depth > 1 then
		return
	end
	local player = Players.LocalPlayer
	local playerGui = player and player:FindFirstChild("PlayerGui")

	-- Player GUI.
	if playerGui then
		for _, d in playerGui:GetDescendants() do
			hideGuiThing(d, false)
		end
		table.insert(
			connections,
			playerGui.DescendantAdded:Connect(function(d)
				hideGuiThing(d, false)
			end)
		)
	end

	-- World GUI and text (signs, bubbles, markers, the giant screen ticker).
	for _, d in workspace:GetDescendants() do
		hideGuiThing(d, true)
	end
	table.insert(
		connections,
		workspace.DescendantAdded:Connect(function(d)
			hideGuiThing(d, true)
		end)
	)

	-- Real NPCs, GlowQuests stars, pets.
	for _, name in HIDE_ROOTS do
		local root = workspace:FindFirstChild(name)
		if root then
			for _, d in root:GetDescendants() do
				hideWorldThing(d)
			end
			table.insert(connections, root.DescendantAdded:Connect(hideWorldThing))
		end
	end

	-- Prompts, core GUI, top bar, mouse.
	promptsWereEnabled = ProximityPromptService.Enabled
	ProximityPromptService.Enabled = false
	pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, false)
	end)
	pcall(function()
		StarterGui:SetCore("TopbarEnabled", false)
	end)
	mouseWasEnabled = UserInputService.MouseIconEnabled
	UserInputService.MouseIconEnabled = false

	-- Characters: re-applied every frame, after the camera scripts (they also
	-- write LocalTransparencyModifier on your own character).
	RunService:BindToRenderStep(RENDER_STEP, Enum.RenderPriority.Camera.Value + 5, hideCharacters)
end

function CleanFrame.exit(force: boolean?)
	if depth <= 0 then
		return
	end
	depth = if force then 0 else depth - 1
	if depth > 0 then
		return
	end
	pcall(function()
		RunService:UnbindFromRenderStep(RENDER_STEP)
	end)
	for _, c in connections do
		c:Disconnect()
	end
	table.clear(connections)
	for i = #restoreList, 1, -1 do
		pcall(restoreList[i])
	end
	table.clear(restoreList)
	table.clear(seen)
	showCharacters()
	ProximityPromptService.Enabled = promptsWereEnabled
	pcall(function()
		StarterGui:SetCoreGuiEnabled(Enum.CoreGuiType.All, true)
	end)
	pcall(function()
		StarterGui:SetCore("TopbarEnabled", true)
	end)
	UserInputService.MouseIconEnabled = mouseWasEnabled
end

return CleanFrame
