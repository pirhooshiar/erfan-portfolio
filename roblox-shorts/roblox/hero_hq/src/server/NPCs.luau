--[[
	NPCs
	----
	Builds and runs the four hero-series characters as R6 rigs:

	  * Blokko     - red hoodie, messy brown hair (plaza, next to spawn)
	  * Max Shine  - gold hero, a slightly too-big star, a gold glove with a counter
	  * Gloom      - gray hero with a dark scarf
	  * Kai        - a kid with a giant red foam finger (in the gym)

	All skin tones are peach / warm, never yellow.

	Each NPC:
	  * says a short line in a speech bubble when a player uses its prompt,
	  * plays Roblox's built-in R6 idle animation (falls back to a gentle head
	    sway if the animation cannot load),
	  * waves when you talk to it.

	NPCs.build() only makes the models, so it is safe to run from the Studio
	command bar in Edit mode to "bake" them into the place.
	NPCs.init() builds any that are missing and wires up talking + idling.

	Quests: NPCs.setTalkHandler(fn) lets QuestService answer a talk first.
	fn(player, npcId) returns a line to say (quest / Daily Cheer text) or nil
	to fall back to the NPC's normal lines.
]]

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local TweenService = game:GetService("TweenService")

local Layout = require(ReplicatedStorage.Shared.Layout)
local RigBuilder = require(script.Parent.RigBuilder)

local C = Layout.Colors
local NPCs = {}

type TalkHandler = (Player, string) -> string?
local talkHandler: TalkHandler? = nil

-- QuestService plugs in here. Only one handler; the last one set wins.
function NPCs.setTalkHandler(handler: TalkHandler?)
	talkHandler = handler
end

local FOLDER_NAME = "HeroNPCs"
local IDLE_ANIMATION = "rbxassetid://180435571" -- Roblox's built-in R6 idle
local WAVE_ANIMATION = "rbxassetid://128777973" -- Roblox's built-in R6 wave
local BUBBLE_SECONDS = 4.5

type NpcDef = {
	id: string,
	displayName: string,
	scale: number,
	colors: RigBuilder.Colors,
	dress: (RigBuilder.Rig) -> (),
	lines: { string },
}

-- Small helper so hair tufts read nicely: a rotated block on the head.
local function tuft(rig, name: string, size: Vector3, pos: Vector3, rot: Vector3, color: Color3)
	rig:add("Head", {
		name = name,
		size = size,
		offset = CFrame.new(pos) * CFrame.Angles(rot.X, rot.Y, rot.Z),
		color = color,
	})
end

local function sneakers(rig, color: Color3)
	for _, leg in { "Left Leg", "Right Leg" } do
		rig:add(leg, {
			name = "Sneaker",
			size = Vector3.new(1.06, 0.42, 1.22),
			offset = CFrame.new(0, -0.8, -0.08),
			color = color,
		})
	end
end

local function hoodDown(rig, color: Color3)
	rig:add("Torso", {
		name = "Hood",
		size = Vector3.new(1.7, 0.7, 0.55),
		offset = CFrame.new(0, 1.05, 0.62),
		color = color,
	})
	rig:add("Torso", {
		name = "HoodBack",
		size = Vector3.new(1.5, 0.9, 0.25),
		offset = CFrame.new(0, 0.6, 0.62),
		color = color,
	})
end

---------------------------------------------------------------------------
-- Character definitions
---------------------------------------------------------------------------

local hoodieRed = Color3.fromRGB(205, 45, 45)
local blokkoHair = Color3.fromRGB(112, 68, 38)

local DEFS: { NpcDef } = {
	{
		id = "Blokko",
		displayName = "Blokko",
		scale = 1,
		colors = {
			head = C.SkinPeach,
			torso = hoodieRed,
			leftArm = hoodieRed,
			rightArm = hoodieRed,
			leftLeg = Color3.fromRGB(48, 72, 132),
			rightLeg = Color3.fromRGB(48, 72, 132),
		},
		dress = function(rig)
			-- Messy brown hair: a cap, a back piece, a fringe and rotated tufts.
			tuft(rig, "HairCap", Vector3.new(1.3, 0.35, 1.3), Vector3.new(0, 0.55, 0.03), Vector3.zero, blokkoHair)
			tuft(rig, "HairBack", Vector3.new(1.3, 0.75, 0.3), Vector3.new(0, 0.2, 0.52), Vector3.zero, blokkoHair)
			tuft(
				rig,
				"Fringe",
				Vector3.new(1.25, 0.28, 0.28),
				Vector3.new(0, 0.42, -0.53),
				Vector3.new(math.rad(-18), 0, math.rad(4)),
				blokkoHair
			)
			tuft(
				rig,
				"Tuft1",
				Vector3.new(0.45, 0.4, 0.45),
				Vector3.new(-0.35, 0.78, 0.1),
				Vector3.new(0.3, 0.2, 0.4),
				blokkoHair
			)
			tuft(
				rig,
				"Tuft2",
				Vector3.new(0.4, 0.45, 0.4),
				Vector3.new(0.25, 0.82, -0.2),
				Vector3.new(-0.2, 0.5, -0.3),
				blokkoHair
			)
			tuft(
				rig,
				"Tuft3",
				Vector3.new(0.35, 0.35, 0.35),
				Vector3.new(0.45, 0.7, 0.35),
				Vector3.new(0.4, 0.1, 0.6),
				blokkoHair
			)
			tuft(
				rig,
				"Tuft4",
				Vector3.new(0.4, 0.4, 0.4),
				Vector3.new(-0.1, 0.8, 0.45),
				Vector3.new(0.6, 0.3, 0.1),
				blokkoHair
			)
			tuft(
				rig,
				"SideL",
				Vector3.new(0.25, 0.5, 0.45),
				Vector3.new(-0.6, 0.3, 0.05),
				Vector3.new(0, 0, 0.3),
				blokkoHair
			)
			tuft(
				rig,
				"SideR",
				Vector3.new(0.25, 0.5, 0.45),
				Vector3.new(0.6, 0.3, 0.05),
				Vector3.new(0, 0, -0.3),
				blokkoHair
			)

			-- Red hoodie details: hood, front pocket, white drawstrings.
			hoodDown(rig, Color3.fromRGB(176, 34, 34))
			rig:add("Torso", {
				name = "Pocket",
				size = Vector3.new(1.4, 0.5, 0.08),
				offset = CFrame.new(0, -0.55, -0.52),
				color = Color3.fromRGB(176, 34, 34),
			})
			for _, x in { -0.25, 0.25 } do
				rig:add("Torso", {
					name = "Drawstring",
					size = Vector3.new(0.08, 0.6, 0.06),
					offset = CFrame.new(x, 0.5, -0.53),
					color = C.White,
				})
			end
			sneakers(rig, C.White)
		end,
		lines = {
			"Hey hero! Welcome to Brightville!",
			"Got a secret code from my video? Type it in the code box!",
			"Check your Collection. Can you find all four?",
			"Jump with your Shadow Bat. Trust me!",
		},
	},
	{
		id = "MaxShine",
		displayName = "Max Shine",
		scale = 1,
		colors = {
			head = C.SkinPeach,
			torso = Color3.fromRGB(246, 186, 48),
			leftArm = Color3.fromRGB(246, 186, 48),
			rightArm = Color3.fromRGB(246, 186, 48),
			leftLeg = Color3.fromRGB(226, 162, 40),
			rightLeg = Color3.fromRGB(226, 162, 40),
		},
		dress = function(rig)
			local hair = Color3.fromRGB(196, 140, 70)
			tuft(rig, "HairCap", Vector3.new(1.3, 0.35, 1.3), Vector3.new(0, 0.55, 0.05), Vector3.zero, hair)
			tuft(rig, "HairBack", Vector3.new(1.3, 0.6, 0.3), Vector3.new(0, 0.25, 0.52), Vector3.zero, hair)
			-- Big heroic swoop.
			tuft(
				rig,
				"Swoop",
				Vector3.new(1.3, 0.45, 0.55),
				Vector3.new(0.12, 0.74, -0.3),
				Vector3.new(math.rad(-12), 0, math.rad(12)),
				hair
			)

			-- The star: a little too big for his chest, and a little crooked.
			rig:addStar(
				"Torso",
				"Star",
				CFrame.new(0, 0.2, -0.56) * CFrame.Angles(0, 0, math.rad(8)),
				1.2,
				0.48,
				Color3.fromRGB(255, 236, 150),
				Enum.Material.Neon
			)

			-- Belt with a small buckle.
			rig:add("Torso", {
				name = "Belt",
				size = Vector3.new(2.06, 0.3, 1.06),
				offset = CFrame.new(0, -0.85, 0),
				color = Color3.fromRGB(120, 72, 30),
			})

			-- The gold glove (right hand), with its button and tiny counter screen.
			rig:add("Right Arm", {
				name = "Glove",
				size = Vector3.new(1.2, 0.95, 1.2),
				offset = CFrame.new(0, -0.58, 0),
				color = Color3.fromRGB(255, 204, 64),
				material = Enum.Material.Metal,
			})
			rig:add("Right Arm", {
				name = "GloveCuff",
				size = Vector3.new(1.3, 0.25, 1.3),
				offset = CFrame.new(0, -0.08, 0),
				color = Color3.fromRGB(230, 170, 40),
				material = Enum.Material.Metal,
			})
			rig:add("Right Arm", {
				name = "GloveButton",
				shape = Enum.PartType.Cylinder,
				size = Vector3.new(0.14, 0.28, 0.28),
				offset = CFrame.new(0.64, -0.3, -0.25),
				color = Color3.fromRGB(255, 226, 90),
				material = Enum.Material.Neon,
			})
			local screen = rig:add("Right Arm", {
				name = "GloveCounter",
				size = Vector3.new(0.06, 0.38, 0.62),
				offset = CFrame.new(0.63, -0.68, 0.1),
				color = Color3.fromRGB(18, 22, 30),
			})
			local gui = Instance.new("SurfaceGui")
			gui.Face = Enum.NormalId.Right
			gui.LightInfluence = 0
			gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
			gui.PixelsPerStud = 200
			gui.Parent = screen
			local digits = Instance.new("TextLabel")
			digits.Name = "Digits"
			digits.Size = UDim2.fromScale(1, 1)
			digits.BackgroundTransparency = 1
			digits.Font = Enum.Font.Code
			digits.TextScaled = true
			digits.TextColor3 = Color3.fromRGB(255, 214, 80)
			digits.Text = "0042"
			digits.Parent = gui

			-- Plain white left glove and white boots.
			rig:add("Left Arm", {
				name = "LeftGlove",
				size = Vector3.new(1.08, 0.6, 1.08),
				offset = CFrame.new(0, -0.72, 0),
				color = C.White,
			})
			for _, leg in { "Left Leg", "Right Leg" } do
				rig:add(leg, {
					name = "Boot",
					size = Vector3.new(1.08, 0.9, 1.1),
					offset = CFrame.new(0, -0.56, -0.02),
					color = C.White,
				})
			end

			-- A soft gold glow around him.
			local light = Instance.new("PointLight")
			light.Color = Color3.fromRGB(255, 210, 90)
			light.Brightness = 1.2
			light.Range = 10
			light.Parent = rig.parts.Torso
		end,
		lines = {
			"Max! Max! Max! ...Is anyone else chanting?",
			"This glove? Totally normal glove. Nothing to see here.",
			"Is my star crooked again? It's just... a little big.",
		},
	},
	{
		id = "Gloom",
		displayName = "Gloom",
		scale = 1,
		colors = {
			head = C.SkinPale,
			torso = Color3.fromRGB(128, 130, 138),
			leftArm = Color3.fromRGB(128, 130, 138),
			rightArm = Color3.fromRGB(128, 130, 138),
			leftLeg = Color3.fromRGB(86, 88, 96),
			rightLeg = Color3.fromRGB(86, 88, 96),
		},
		dress = function(rig)
			local hair = Color3.fromRGB(62, 62, 70)
			tuft(rig, "HairCap", Vector3.new(1.3, 0.35, 1.3), Vector3.new(0, 0.55, 0.05), Vector3.zero, hair)
			tuft(rig, "HairBack", Vector3.new(1.3, 0.8, 0.3), Vector3.new(0, 0.15, 0.52), Vector3.zero, hair)
			-- A sad fringe that falls over one eye.
			tuft(
				rig,
				"Fringe",
				Vector3.new(0.8, 0.5, 0.25),
				Vector3.new(-0.25, 0.3, -0.55),
				Vector3.new(0, 0, math.rad(-20)),
				hair
			)

			hoodDown(rig, Color3.fromRGB(108, 110, 118))

			-- The dark scarf: a wrap around the neck and a hanging tail.
			local scarf = Color3.fromRGB(34, 34, 46)
			rig:add("Torso", {
				name = "ScarfWrap",
				size = Vector3.new(2.1, 0.45, 1.25),
				offset = CFrame.new(0, 0.86, 0),
				color = scarf,
			})
			rig:add("Torso", {
				name = "ScarfTail",
				size = Vector3.new(0.45, 1.2, 0.12),
				offset = CFrame.new(-0.45, 0.22, -0.6) * CFrame.Angles(0, 0, math.rad(6)),
				color = scarf,
			})
			rig:add("Torso", {
				name = "ScarfTailBack",
				size = Vector3.new(0.45, 0.9, 0.12),
				offset = CFrame.new(0.4, 0.35, 0.68) * CFrame.Angles(math.rad(-8), 0, math.rad(-10)),
				color = scarf,
			})

			-- A faint star-shaped spot on his chest (series detail).
			rig:addStar("Torso", "Spot", CFrame.new(0.35, 0.05, -0.53), 0.42, 0.17, Color3.fromRGB(96, 98, 108))
			sneakers(rig, Color3.fromRGB(200, 200, 206))
		end,
		lines = {
			"Oh. You're not booing. ...Thanks.",
			"Cheering is free. Try it on someone today.",
			"Shh. Did you hear a click?",
		},
	},
	{
		id = "Kai",
		displayName = "Kai",
		scale = 0.85, -- he's a kid
		colors = {
			head = C.SkinWarm,
			torso = Color3.fromRGB(196, 40, 52),
			leftArm = Color3.fromRGB(196, 40, 52),
			rightArm = Color3.fromRGB(196, 40, 52),
			leftLeg = Color3.fromRGB(52, 62, 96),
			rightLeg = Color3.fromRGB(52, 62, 96),
		},
		dress = function(rig)
			local hair = Color3.fromRGB(32, 28, 30)
			tuft(rig, "HairCap", Vector3.new(1.3, 0.35, 1.3), Vector3.new(0, 0.55, 0.05), Vector3.zero, hair)
			tuft(rig, "HairBack", Vector3.new(1.3, 0.6, 0.3), Vector3.new(0, 0.25, 0.52), Vector3.zero, hair)
			tuft(rig, "Spike1", Vector3.new(0.35, 0.5, 0.35), Vector3.new(-0.3, 0.85, 0), Vector3.new(0, 0, 0.35), hair)
			tuft(
				rig,
				"Spike2",
				Vector3.new(0.35, 0.55, 0.35),
				Vector3.new(0.05, 0.9, -0.15),
				Vector3.new(-0.3, 0, 0),
				hair
			)
			tuft(
				rig,
				"Spike3",
				Vector3.new(0.35, 0.5, 0.35),
				Vector3.new(0.35, 0.85, 0.1),
				Vector3.new(0, 0, -0.35),
				hair
			)

			hoodDown(rig, Color3.fromRGB(160, 30, 42))

			-- Blue backpack.
			rig:add("Torso", {
				name = "Backpack",
				size = Vector3.new(1.5, 1.6, 0.6),
				offset = CFrame.new(0, -0.05, 0.8),
				color = Color3.fromRGB(60, 120, 220),
			})
			rig:add("Torso", {
				name = "BackpackFlap",
				size = Vector3.new(1.52, 0.5, 0.64),
				offset = CFrame.new(0, 0.55, 0.81),
				color = Color3.fromRGB(44, 96, 190),
			})

			-- The giant red foam "#1" finger on his right hand.
			-- (His arm gets raised after spawning (raiseRightArm), so the "#1" goes on the Back face.)
			local foamRed = Color3.fromRGB(232, 40, 52)
			local palm = rig:add("Right Arm", {
				name = "FoamPalm",
				size = Vector3.new(1.4, 1.2, 1.4),
				offset = CFrame.new(0, -1.5, 0),
				color = foamRed,
			})
			rig:add("Right Arm", {
				name = "FoamFinger",
				size = Vector3.new(0.5, 1.8, 0.5),
				offset = CFrame.new(0, -2.95, -0.05),
				color = foamRed,
			})
			rig:add("Right Arm", {
				name = "FoamThumb",
				size = Vector3.new(0.4, 0.7, 0.4),
				offset = CFrame.new(0.6, -1.35, -0.35) * CFrame.Angles(0, 0, math.rad(-25)),
				color = foamRed,
			})
			local gui = Instance.new("SurfaceGui")
			gui.Face = Enum.NormalId.Back
			gui.LightInfluence = 0
			gui.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
			gui.PixelsPerStud = 100
			gui.Parent = palm
			local label = Instance.new("TextLabel")
			label.Size = UDim2.fromScale(1, 1)
			label.BackgroundTransparency = 1
			label.Font = Enum.Font.FredokaOne
			label.TextScaled = true
			label.TextColor3 = C.White
			label.Text = "#1"
			label.Parent = gui

			sneakers(rig, Color3.fromRGB(240, 240, 240))
		end,
		lines = {
			"I'm Kai, the loudest kid in Brightville! GO, GLOOM!",
			"Pick your hero carefully. Trust me.",
			"Bet you can't climb that rope to the top!",
		},
	},
}

NPCs.defs = DEFS

---------------------------------------------------------------------------
-- Building
---------------------------------------------------------------------------

local function getFolder(): Folder
	local folder = workspace:FindFirstChild(FOLDER_NAME)
	if not folder then
		folder = Instance.new("Folder")
		folder.Name = FOLDER_NAME
		folder.Parent = workspace
	end
	return folder :: Folder
end

-- Raises Kai's foam-finger arm. Done after the rig is in the world, so the
-- welded foam finger follows the arm.
local function raiseRightArm(model: Model)
	local torso = model:FindFirstChild("Torso")
	local shoulder = torso and torso:FindFirstChild("Right Shoulder")
	if shoulder and shoulder:IsA("Motor6D") and not model:GetAttribute("ArmRaised") then
		shoulder.C0 = shoulder.C0 * CFrame.Angles(0, 0, math.rad(165))
		model:SetAttribute("ArmRaised", true)
	end
end

local function buildOne(def: NpcDef, folder: Folder): Model
	local s = def.scale
	local floor = Layout.npcFloorCFrame(def.id)
	local rootCFrame = floor * CFrame.new(0, 3 * s, 0)
	local rig = RigBuilder.new(def.displayName, rootCFrame, { scale = s, colors = def.colors })
	def.dress(rig)
	rig.model:SetAttribute("NpcId", def.id)
	rig.model.Parent = folder
	if def.id == "Kai" then
		raiseRightArm(rig.model)
	end
	return rig.model
end

-- Builds any NPC that is not already in workspace.HeroNPCs. Safe in Edit mode.
function NPCs.build(): Folder
	local folder = getFolder()
	for _, def in DEFS do
		if not folder:FindFirstChild(def.displayName) then
			buildOne(def, folder)
		end
	end
	return folder
end

---------------------------------------------------------------------------
-- Talking and idling (runtime only)
---------------------------------------------------------------------------

local function showBubble(model: Model, text: string)
	local head = model:FindFirstChild("Head")
	if not head then
		return
	end
	local old = head:FindFirstChild("SpeechBubble")
	if old then
		old:Destroy()
	end

	local billboard = Instance.new("BillboardGui")
	billboard.Name = "SpeechBubble"
	billboard.Size = UDim2.new(10, 0, 2.6, 0)
	billboard.StudsOffset = Vector3.new(0, 3.2, 0)
	billboard.MaxDistance = 70
	billboard.LightInfluence = 0
	billboard.AlwaysOnTop = false

	local frame = Instance.new("Frame")
	frame.Size = UDim2.fromScale(1, 1)
	frame.BackgroundColor3 = C.White
	frame.BorderSizePixel = 0
	frame.Parent = billboard
	local corner = Instance.new("UICorner")
	corner.CornerRadius = UDim.new(0.3, 0)
	corner.Parent = frame
	local stroke = Instance.new("UIStroke")
	stroke.Color = C.Dark
	stroke.Thickness = 2
	stroke.Parent = frame
	local padding = Instance.new("UIPadding")
	padding.PaddingLeft = UDim.new(0.05, 0)
	padding.PaddingRight = UDim.new(0.05, 0)
	padding.PaddingTop = UDim.new(0.1, 0)
	padding.PaddingBottom = UDim.new(0.1, 0)
	padding.Parent = frame

	local label = Instance.new("TextLabel")
	label.Size = UDim2.fromScale(1, 1)
	label.BackgroundTransparency = 1
	label.Font = Enum.Font.FredokaOne
	label.TextScaled = true
	label.TextWrapped = true
	label.TextColor3 = C.Dark
	label.Text = text
	label.Parent = frame

	billboard.Parent = head
	task.delay(BUBBLE_SECONDS, function()
		if billboard.Parent then
			billboard:Destroy()
		end
	end)
end

local function loadTrack(animator: Animator, id: string): AnimationTrack?
	local animation = Instance.new("Animation")
	animation.AnimationId = id
	local ok, track = pcall(function()
		return animator:LoadAnimation(animation)
	end)
	if ok then
		return track
	end
	warn("[NPCs] Could not load animation " .. id .. ": " .. tostring(track))
	return nil
end

-- Fallback idle: a slow head sway using the Neck joint.
local function swayFallback(model: Model)
	local torso = model:FindFirstChild("Torso")
	local neck = torso and torso:FindFirstChild("Neck")
	if not (neck and neck:IsA("Motor6D")) then
		return
	end
	local base = neck.C0
	local info = TweenInfo.new(2.4, Enum.EasingStyle.Sine, Enum.EasingDirection.InOut, -1, true)
	TweenService:Create(neck, info, { C0 = base * CFrame.Angles(0, 0, math.rad(6)) }):Play()
end

local function wire(model: Model, def: NpcDef)
	local humanoid = model:FindFirstChildOfClass("Humanoid")
	local root = model:FindFirstChild("HumanoidRootPart") :: BasePart?
	if not humanoid or not root then
		return
	end

	-- Idle animation, started at a random moment so the NPCs don't move in sync.
	local animator = humanoid:FindFirstChildOfClass("Animator")
	if not animator then
		animator = Instance.new("Animator")
		animator.Parent = humanoid
	end
	local idle = loadTrack(animator :: Animator, IDLE_ANIMATION)
	local wave = loadTrack(animator :: Animator, WAVE_ANIMATION)
	if idle then
		idle.Looped = true
		idle.Priority = Enum.AnimationPriority.Idle
		task.delay(math.random() * 1.5, function()
			idle:Play(0.3, 1, 0.9 + math.random() * 0.2)
		end)
	else
		swayFallback(model)
	end

	-- Talk prompt (works with mouse, touch and gamepad).
	local prompt = root:FindFirstChild("TalkPrompt") :: ProximityPrompt?
	if not prompt then
		local newPrompt = Instance.new("ProximityPrompt")
		newPrompt.Name = "TalkPrompt"
		newPrompt.ActionText = "Talk"
		newPrompt.ObjectText = def.displayName
		newPrompt.HoldDuration = 0
		newPrompt.MaxActivationDistance = 12
		newPrompt.RequiresLineOfSight = false
		newPrompt.Parent = root
		prompt = newPrompt
	end

	local nextLine = 1
	local busyUntil = 0
	(prompt :: ProximityPrompt).Triggered:Connect(function(player: Player)
		-- Quests first: a quest line always shows, even if the NPC just spoke.
		local questLine: string? = nil
		if talkHandler then
			local ok, line = pcall(talkHandler, player, def.id)
			if ok and type(line) == "string" then
				questLine = line
			elseif not ok then
				warn("[NPCs] talk handler error: " .. tostring(line))
			end
		end
		local now = os.clock()
		if now < busyUntil and not questLine then
			return
		end
		busyUntil = now + 1.2
		if questLine then
			showBubble(model, questLine)
		else
			showBubble(model, def.lines[nextLine])
			nextLine = nextLine % #def.lines + 1
		end
		if wave and def.id ~= "Kai" then -- Kai's arm is busy holding his foam finger
			wave:Play(0.2)
		end
	end)
end

-- Builds missing NPCs and makes all of them talk and idle.
function NPCs.init()
	local folder = NPCs.build()
	for _, def in DEFS do
		local model = folder:FindFirstChild(def.displayName)
		if model and model:IsA("Model") then
			if def.id == "Kai" then
				raiseRightArm(model)
			end
			wire(model, def)
		end
	end
end

return NPCs
